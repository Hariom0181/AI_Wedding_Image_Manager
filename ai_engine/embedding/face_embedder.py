
import cv2
import numpy as np

from insightface.app import FaceAnalysis


class FaceEmbedder:

    def __init__(self):

        self.app = FaceAnalysis(
            name="buffalo_l",
            providers=["CPUExecutionProvider"]
        )

        self.app.prepare(
            ctx_id=-1,
            det_size=(640, 640)
        )

    def generate_embeddings(self, image_path):

        """
        Detect faces and generate normalized
        512-dimensional ArcFace embeddings.

        Returns:
            A list of dictionaries containing
            face index and embedding vector.
        """

        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(
                f"Unable to read image: {image_path}"
            )

        faces = self.app.get(image)

        results = []

        for index, face in enumerate(faces):

            embedding = np.asarray(
                face.normed_embedding,
                dtype=np.float32
            )

            if embedding.shape != (512,):
                raise ValueError(
                    f"Expected 512 dimensions, got {embedding.shape}"
                )

            if not np.all(np.isfinite(embedding)):
                raise ValueError(
                    "Embedding contains invalid numerical values."
                )

            results.append({
                "face_index": index,
                "embedding": embedding
            })

        return results
