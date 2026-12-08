
from pathlib import Path

from ai_engine.embedding.face_embedder import FaceEmbedder
from ai_engine.matching.face_matcher import FaceMatcher


BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_DIR = BASE_DIR / "storage" / "events" / "1"

DATASET_DIR = (
    BASE_DIR / "storage" / "events" / "1" / "validation"
)

IMAGE_1 = DATASET_DIR / "same_person" / "person_01.jpg"
IMAGE_2 = DATASET_DIR / "same_person" / "person_02.jpg"
IMAGE_3 = DATASET_DIR / "different_people" / "person_01.jpg"

THRESHOLD = 0.4447

embedder = FaceEmbedder()
matcher = FaceMatcher()


def get_embedding(image_path):
    results = embedder.generate_embeddings(image_path)

    if not results:
        raise ValueError(f"No face detected: {image_path.name}")

    return results[0]["embedding"]


embedding_1 = get_embedding(IMAGE_1)
embedding_2 = get_embedding(IMAGE_2)
embedding_3 = get_embedding(IMAGE_3)


# Same-person comparison
result_same = matcher.is_match(
    embedding_1,
    embedding_2,
    THRESHOLD
)

# Different-person comparison
result_different = matcher.is_match(
    embedding_1,
    embedding_3,
    THRESHOLD
)


print("\n========== THRESHOLD TEST ==========")

print("\nSame person:")
print("Similarity:", round(result_same["similarity"], 4))
print("Match:", result_same["is_match"])

print("\nDifferent people:")
print("Similarity:", round(result_different["similarity"], 4))
print("Match:", result_different["is_match"])

print("\nThreshold:", THRESHOLD)
print("\nThreshold testing completed.")
