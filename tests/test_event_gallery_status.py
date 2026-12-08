
from types import SimpleNamespace

import backend.services.event_service as event_service


def run_status_test(monkeypatch, photo_statuses, expected_status):
    photos = [
        SimpleNamespace(processing_status=status)
        for status in photo_statuses
    ]

    updated = {}

    monkeypatch.setattr(
        event_service,
        "get_photos_by_event",
        lambda db, event_id: photos
    )

    def mock_update_event(db, event_id, **updates):
        updated.update(updates)
        return SimpleNamespace(
            id=event_id,
            gallery_status=updates["gallery_status"]
        )

    monkeypatch.setattr(
        event_service,
        "update_event",
        mock_update_event
    )

    result = event_service.refresh_event_gallery_status(
        db=None,
        event_id=1
    )

    assert result.gallery_status == expected_status
    assert updated["gallery_status"] == expected_status


def test_empty_gallery(monkeypatch):
    run_status_test(monkeypatch, [], "created")


def test_gallery_processing(monkeypatch):
    run_status_test(
        monkeypatch,
        ["completed", "processing", "pending"],
        "processing"
    )


def test_gallery_ready(monkeypatch):
    run_status_test(
        monkeypatch,
        ["completed", "completed", "completed"],
        "ready"
    )


def test_gallery_failed(monkeypatch):
    run_status_test(
        monkeypatch,
        ["completed", "failed", "completed"],
        "failed"
    )


def test_processing_takes_priority_over_failure(monkeypatch):
    run_status_test(
        monkeypatch,
        ["completed", "failed", "processing"],
        "processing"
    )


def test_unknown_status_does_not_mark_gallery_ready(monkeypatch):
    run_status_test(
        monkeypatch,
        ["completed", "unknown"],
        "processing"
    )
