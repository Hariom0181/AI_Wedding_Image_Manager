
from pathlib import Path

import cv2
import numpy as np
from insightface.utils.face_align import norm_crop


class FaceAligner:

    def __init__(self, image_size=112):
        self.image_size = image_size

    def align_face(self, image, landmarks):
        """
        Align a detected face using its five facial landmarks.
        """

        landmarks = np.asarray(
            landmarks,
            dtype=np.float32
        )

        if landmarks.shape != (5, 2):
            raise ValueError(
                "Expected exactly five facial landmarks."
            )

        aligned_face = norm_crop(
            image,
            landmark=landmarks,
            image_size=self.image_size
        )

        return aligned_face

    def align_and_save(self, image, landmarks, output_path):
        """
        Align a face and save the resulting image.
        """

        aligned_face = self.align_face(image, landmarks)

        output_path = Path(output_path)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        success = cv2.imwrite(
            str(output_path),
            aligned_face
        )

        if not success:
            raise IOError(
                f"Could not save aligned face: {output_path}"
            )

        return aligned_face
