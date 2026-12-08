
from insightface.app import FaceAnalysis

# Initialize the AI model
app = FaceAnalysis(
    name="buffalo_l",
    providers=["CPUExecutionProvider"]
)

# Prepare model for CPU inference
app.prepare(ctx_id=-1, det_size=(640, 640))

print("InsightFace model initialized successfully!")
print("Detection and recognition models are ready.")
