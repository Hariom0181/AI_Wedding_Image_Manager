
import json

import numpy as np
import pytest
from types import SimpleNamespace

from backend.services import guest_matching_service as service_module
from backend.services.guest_matching_service import GuestMatchingService


class FakeEmbedder:
    def __init__(self, faces):
        self.faces = faces

    def generate_embeddings(self, image_path):
        return self.faces


def make_embedding(index=0):
    vector = np.zeros(512, dtype=np.float32)
    vector[index] = 1.0
    return vector


def make_stored_embedding(photo_id, vector, embedding_id=1):
    return SimpleNamespace(
        id=embedding_id,
        photo_id=photo_id,
        embedding_json=json.dumps(vector.tolist())
    )


@pytest.fixture
def setup_matching(monkeypatch):
    event = SimpleNamespace(
        id=1,
        gallery_status="ready"
    )

    monkeypatch.setattr(
        service_module,
        "get_event_by_id",
        lambda db, event_id: event if event_id == 1 else None
    )

    stored_embeddings = []

    monkeypatch.setattr(
        service_module,
        "get_embeddings_by_event",
        lambda db, event_id: stored_embeddings
    )

    selfie_embedding = make_embedding(0)

    embedder = FakeEmbedder([
        {
            "face_index": 0,
            "embedding": selfie_embedding
        }
    ])

    matching_service = GuestMatchingService(
        embedder=embedder
    )

    return matching_service, stored_embeddings, event, embedder


def test_event_not_found(setup_matching):
    matching_service, _, _, _ = setup_matching

    with pytest.raises(ValueError, match="Event not found"):
        matching_service.find_matching_photos(
            db=None,
            event_id=2,
            selfie_path="selfie.jpg"
        )


def test_gallery_not_ready(setup_matching):
    matching_service, _, event, _ = setup_matching
    event.gallery_status = "processing"

    with pytest.raises(ValueError, match="not ready"):
        matching_service.find_matching_photos(
            db=None,
            event_id=1,
            selfie_path="selfie.jpg"
        )


def test_no_face_detected(setup_matching):
    matching_service, _, _, embedder = setup_matching
    embedder.faces = []

    with pytest.raises(ValueError, match="No face detected"):
        matching_service.find_matching_photos(
            db=None,
            event_id=1,
            selfie_path="selfie.jpg"
        )


def test_multiple_faces_detected(setup_matching):
    matching_service, _, _, embedder = setup_matching

    embedder.faces = [
        {"face_index": 0, "embedding": make_embedding(0)},
        {"face_index": 1, "embedding": make_embedding(1)}
    ]

    with pytest.raises(ValueError, match="Multiple faces"):
        matching_service.find_matching_photos(
            db=None,
            event_id=1,
            selfie_path="selfie.jpg"
        )


def test_successful_matching_and_duplicate_removal(setup_matching):
    matching_service, stored_embeddings, _, _ = setup_matching

    # Two faces in photo 10 match the guest.
    stored_embeddings.extend([
        make_stored_embedding(10, make_embedding(0), 1),
        make_stored_embedding(10, make_embedding(0), 2),

        # Another matching photograph.
        make_stored_embedding(20, make_embedding(0), 3),

        # A different face that should not match.
        make_stored_embedding(30, make_embedding(1), 4)
    ])

    result = matching_service.find_matching_photos(
        db=None,
        event_id=1,
        selfie_path="selfie.jpg"
    )

    assert result["event_id"] == 1
    assert result["total_embeddings_searched"] == 4
    assert result["total_matching_photos"] == 2

    photo_ids = [
        item["photo_id"] for item in result["matches"]
    ]

    assert len(photo_ids) == len(set(photo_ids))
    assert set(photo_ids) == {10, 20}


def test_no_matching_photos(setup_matching):
    matching_service, stored_embeddings, _, _ = setup_matching

    stored_embeddings.append(
        make_stored_embedding(30, make_embedding(1))
    )

    result = matching_service.find_matching_photos(
        db=None,
        event_id=1,
        selfie_path="selfie.jpg"
    )

    assert result["total_matching_photos"] == 0
    assert result["matches"] == []


def test_invalid_threshold(setup_matching):
    matching_service, _, _, _ = setup_matching

    with pytest.raises(ValueError, match="Threshold"):
        matching_service.find_matching_photos(
            db=None,
            event_id=1,
            selfie_path="selfie.jpg",
            threshold=1.5
        )
