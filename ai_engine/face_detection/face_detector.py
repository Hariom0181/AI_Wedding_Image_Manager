
from pathlib import Path

import cv2
from insightface.app import FaceAnalysis


class FaceDetector:
    def __init__(self, det_size=(640, 640)):
        """
        Initialize the InsightFace face detection model.
        """

        self.app = FaceAnalysis(
            name="buffalo_l",
            providers=["CPUExecutionProvider"]
        )

        self.app.prepare(
            ctx_id=-1,
            det_size=det_size
        )

    def detect_faces(self, image_path):
        """
        Detect all faces present in an image.

        Returns:
            A list containing bounding boxes,
            confidence scores and facial landmarks.
        """

        image_path = Path(image_path)

        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(
                f"Unable to read image: {image_path}"
            )

        faces = self.app.get(image)

        results = []

        for face in faces:

            bbox = [
                int(round(float(value)))
                for value in face.bbox
            ]

            confidence = float(face.det_score)

            landmarks = face.kps.tolist()

            results.append({
                "bbox": bbox,
                "confidence": confidence,
                "landmarks": landmarks
            })

        return results
