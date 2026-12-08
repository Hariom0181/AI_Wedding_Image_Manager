
from pathlib import Path

import cv2

from ai_engine.face_detection.face_detector import FaceDetector
from ai_engine.face_recognition.face_aligner import FaceAligner


BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = (
    BASE_DIR
    / "storage"
    / "events"
    / "1"
    / "493ca35011df476cac702a788df84013.png"
)

OUTPUT_DIR = BASE_DIR / "storage" / "processed" / "aligned_faces"

# Load original photograph
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise ValueError("Could not load input photograph.")

# Detect faces
detector = FaceDetector()
faces = detector.detect_faces(IMAGE_PATH)

# Initialize aligner
aligner = FaceAligner(image_size=112)

print(f"Detected faces: {len(faces)}")

for index, face in enumerate(faces, start=1):

    landmarks = face["landmarks"]

    output_path = (
        OUTPUT_DIR / f"aligned_face_{index}.jpg"
    )

    aligned_face = aligner.align_and_save(
        image=image,
        landmarks=landmarks,
        output_path=output_path
    )

    print(
        f"Face {index}: "
        f"Aligned dimensions = "
        f"{aligned_face.shape[1]}x{aligned_face.shape[0]}"
    )

    print(f"Saved: {output_path}")

print("Face alignment completed.")
