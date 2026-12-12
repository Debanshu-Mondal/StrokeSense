
import torch
from src.model import SiameseNetwork

CHECKPOINT_PATH = "models/strokesense_best.pth"

# Initialize model
model = SiameseNetwork(embedding_dim=128)

# Load checkpoint
checkpoint = torch.load(
    CHECKPOINT_PATH,
    map_location="cpu",
    weights_only=True
)

# Handle both checkpoint formats
if "model_state_dict" in checkpoint:
    state_dict = checkpoint["model_state_dict"]
else:
    state_dict = checkpoint

# Strict loading checks every parameter name and shape
model.load_state_dict(state_dict, strict=True)

model.eval()

print("Model loaded successfully!")
print("Architecture:", model)
print("Total parameters:", sum(p.numel() for p in model.parameters()))

# Test input dimensions
dummy_image = torch.rand(1, 1, 155, 220)

with torch.no_grad():
    embedding = model.get_embedding(dummy_image)

print("Input shape:", dummy_image.shape)
print("Embedding shape:", embedding.shape)
print("Embedding norm:", embedding.norm(p=2, dim=1).item())
