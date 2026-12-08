
from pathlib import Path

from ai_engine.face_detection.face_detector import FaceDetector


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

detector = FaceDetector()

results = detector.detect_faces(IMAGE_PATH)

print("\nMULTIPLE FACE DETECTION RESULTS")
print("--------------------------------")

print("Total faces detected:", len(results))

for face in results:
    print(f"\nFace index: {results.index(face)}")
    print("Bounding box:", face["bbox"])
    print("Confidence:", round(face["confidence"], 4))

print("\nDetection test completed.")
