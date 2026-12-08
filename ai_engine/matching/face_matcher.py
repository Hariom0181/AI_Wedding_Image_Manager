
import numpy as np


class FaceMatcher:

    def calculate_similarity(self, embedding1, embedding2):
        """
        Calculate cosine similarity between two face embeddings.
        """

        embedding1 = np.asarray(embedding1, dtype=np.float32)
        embedding2 = np.asarray(embedding2, dtype=np.float32)

        if embedding1.shape != (512,) or embedding2.shape != (512,):
            raise ValueError("Both embeddings must contain exactly 512 values.")

        if not np.all(np.isfinite(embedding1)) or not np.all(np.isfinite(embedding2)):
            raise ValueError("Embeddings must contain only finite values.")

        norm1 = np.linalg.norm(embedding1)
        norm2 = np.linalg.norm(embedding2)

        if norm1 == 0 or norm2 == 0:
            raise ValueError("Embedding cannot be a zero vector.")

        similarity = np.dot(embedding1, embedding2) / (norm1 * norm2)

        return float(np.clip(similarity, -1.0, 1.0))
    
    def is_match(self, embedding1, embedding2, threshold=0.4447):
        """
        Determine whether two face embeddings match.

        Returns:
            similarity: Cosine similarity score
            is_match: True or False
        """

        if not -1.0 <= threshold <= 1.0:
            raise ValueError("Threshold must be between -1 and 1.")

        similarity = self.calculate_similarity(
            embedding1,
            embedding2
        )

        return {
            "similarity": similarity,
            "is_match": similarity >= threshold
        }

