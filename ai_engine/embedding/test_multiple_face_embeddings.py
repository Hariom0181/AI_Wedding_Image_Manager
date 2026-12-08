
from pathlib import Path
import numpy as np

from ai_engine.embedding.face_embedder import FaceEmbedder


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "storage"
    / "events"
    / "1"
    / "validation"
    / "multiple_faces"
    / "group_photo.jpg"
)

embedder = FaceEmbedder()
results = embedder.generate_embeddings(IMAGE_PATH)

print("\nMULTIPLE FACE EMBEDDING RESULTS")
print("--------------------------------")

print("Total faces processed:", len(results))

for result in results:
    embedding = result["embedding"]

    print(f"\nFace index: {result['face_index']}")
    print("Embedding shape:", embedding.shape)
    print("Data type:", embedding.dtype)
    print("L2 norm:", round(float(np.linalg.norm(embedding)), 6))
    print("All values finite:", np.all(np.isfinite(embedding)))

print("\nEmbedding generation completed.")
