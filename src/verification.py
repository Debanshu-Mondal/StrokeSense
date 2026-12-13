
import json
import torch
import torch.nn.functional as F

from pathlib import Path
from src.model import SiameseNetwork
from src.preprocessing import preprocess_signature


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "models" / "strokesense_config.json"
CHECKPOINT_PATH = BASE_DIR / "models" / "strokesense_best.pth"


class SignatureVerifier:

    def __init__(self):
        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        with open(CONFIG_PATH, "r") as file:
            self.config = json.load(file)

        self.threshold = self.config["verification_threshold"]

        self.model = SiameseNetwork(
            embedding_dim=self.config["embedding_dimension"]
        )

        checkpoint = torch.load(
            CHECKPOINT_PATH,
            map_location=self.device,
            weights_only=True
        )

        state_dict = (
            checkpoint["model_state_dict"]
            if "model_state_dict" in checkpoint
            else checkpoint
        )

        self.model.load_state_dict(state_dict, strict=True)
        self.model.to(self.device)
        self.model.eval()

    def verify(self, signature_a, signature_b):

        # Preprocess both signatures using the same pipeline
        image_a = preprocess_signature(signature_a).unsqueeze(0)
        image_b = preprocess_signature(signature_b).unsqueeze(0)

        image_a = image_a.to(self.device)
        image_b = image_b.to(self.device)

        with torch.no_grad():

            embedding_a = self.model.get_embedding(image_a)
            embedding_b = self.model.get_embedding(image_b)

            distance = F.pairwise_distance(
                embedding_a,
                embedding_b,
                p=2
            ).item()

        is_match = distance <= self.threshold

        return {
            "distance": distance,
            "threshold": self.threshold,
            "is_match": is_match,
            "result": "Match" if is_match else "Non-Match"
        }


if __name__ == "__main__":
    verifier = SignatureVerifier()
    print("StrokeSense verifier initialized successfully.")
    print("Device:", verifier.device)
    print("Threshold:", verifier.threshold)
