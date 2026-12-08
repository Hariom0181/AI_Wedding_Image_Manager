
from pathlib import Path
from itertools import combinations, product
import numpy as np

from ai_engine.embedding.face_embedder import FaceEmbedder
from ai_engine.matching.face_matcher import FaceMatcher


BASE_DIR = Path(__file__).resolve().parents[2]

DATASET_DIR = BASE_DIR / "storage" / "events" / "1" / "validation"

SAME_PERSON_DIR = DATASET_DIR / "same_person"
DIFFERENT_PEOPLE_DIR = DATASET_DIR / "different_people"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def get_images(folder):
    return sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def generate_embeddings(embedder, images, group_name):
    embeddings = {}

    for index, image_path in enumerate(images, start=1):
        results = embedder.generate_embeddings(image_path)

        if len(results) != 1:
            raise ValueError(
                f"{image_path.name}: Expected exactly 1 face, "
                f"but detected {len(results)}."
            )

        embeddings[image_path.name] = results[0]["embedding"]

        print(
            f"{group_name}: Processed "
            f"{index}/{len(images)} - {image_path.name}"
        )

    return embeddings


def get_statistics(scores):
    scores = np.asarray(scores, dtype=np.float32)

    return {
        "count": len(scores),
        "minimum": float(np.min(scores)),
        "maximum": float(np.max(scores)),
        "mean": float(np.mean(scores)),
        "median": float(np.median(scores))
    }


def print_statistics(title, scores):
    stats = get_statistics(scores)

    print(f"\n{title}")
    print("-" * 40)
    print("Comparisons:", stats["count"])
    print("Minimum:", round(stats["minimum"], 4))
    print("Maximum:", round(stats["maximum"], 4))
    print("Mean:", round(stats["mean"], 4))
    print("Median:", round(stats["median"], 4))


def main():
    same_images = get_images(SAME_PERSON_DIR)
    different_images = get_images(DIFFERENT_PEOPLE_DIR)

    if len(same_images) != 10 or len(different_images) != 10:
        raise ValueError(
            "Expected exactly 10 images in each validation folder."
        )

    print("Initializing ArcFace...")
    embedder = FaceEmbedder()
    matcher = FaceMatcher()

    print("\nGenerating embeddings...")

    same_embeddings = generate_embeddings(
        embedder, same_images, "Same person"
    )

    different_embeddings = generate_embeddings(
        embedder, different_images, "Different people"
    )

    positive_scores = [
        matcher.calculate_similarity(
            same_embeddings[a.name],
            same_embeddings[b.name]
        )
        for a, b in combinations(same_images, 2)
    ]

    negative_scores = [
        matcher.calculate_similarity(
            same_embeddings[a.name],
            different_embeddings[b.name]
        )
        for a, b in product(same_images, different_images)
    ]

    different_people_scores = [
        matcher.calculate_similarity(
            different_embeddings[a.name],
            different_embeddings[b.name]
        )
        for a, b in combinations(different_images, 2)
    ]

    print("\n========== VALIDATION RESULTS ==========")

    print_statistics(
        "SAME-PERSON COMPARISONS",
        positive_scores
    )

    print_statistics(
        "SAME VS DIFFERENT PERSON",
        negative_scores
    )

    print_statistics(
        "DIFFERENT-PEOPLE COMPARISONS",
        different_people_scores
    )

    print("\nTotal comparisons:", (
        len(positive_scores)
        + len(negative_scores)
        + len(different_people_scores)
    ))

    print("\nValidation experiment completed.")


if __name__ == "__main__":
    main()
