
from pathlib import Path
import cv2

from ai_engine.face_detection.face_detector import FaceDetector


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Input wedding photograph
IMAGE_PATH = (
    BASE_DIR
    / "storage"
    / "events"
    / "1"
    / "493ca35011df476cac702a788df84013.png"
)

# Output directory
OUTPUT_DIR = BASE_DIR / "storage" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_PATH = OUTPUT_DIR / "face_detection_result.png"


# Initialize detector
detector = FaceDetector()

# Detect faces
faces = detector.detect_faces(IMAGE_PATH)

# Load image for visualization
image = cv2.imread(str(IMAGE_PATH))

print(f"Total faces detected: {len(faces)}")

for index, face in enumerate(faces, start=1):

    x1, y1, x2, y2 = face["bbox"]

    confidence = face["confidence"]

    # Draw bounding box
    cv2.rectangle(
        image,
        (x1, y1),
        (x2, y2),
        (0, 255, 0),
        2
    )

    # Draw confidence score
    label = f"Face {index}: {confidence:.2f}"

    cv2.putText(
        image,
        label,
        (x1, max(y1 - 10, 20)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

    print(
        f"Face {index}: "
        f"Bounding box={face['bbox']}, "
        f"Confidence={confidence:.4f}"
    )

# Save output image
cv2.imwrite(str(OUTPUT_PATH), image)

print(f"\nDetection result saved at: {OUTPUT_PATH}")
