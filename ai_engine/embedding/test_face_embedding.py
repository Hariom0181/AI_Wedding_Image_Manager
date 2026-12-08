
from pathlib import Path
import numpy as np

from ai_engine.embedding.face_embedder import FaceEmbedder


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "storage"
    / "events"
    / "1"
    / "493ca35011df476cac702a788df84013.png"
)

# Initialize embedding generator
embedder = FaceEmbedder()

# Generate embeddings
results = embedder.generate_embeddings(IMAGE_PATH)

print("Total faces processed:", len(results))

for result in results:

    embedding = result["embedding"]

    print("\nFace index:", result["face_index"])
    print("Embedding shape:", embedding.shape)
    print("Data type:", embedding.dtype)
    print("L2 norm:", np.linalg.norm(embedding))
    print("All values finite:", np.all(np.isfinite(embedding)))

    print("First 10 values:")
    print(embedding[:10])

print("\nFace embedding generation completed.")
