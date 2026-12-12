
import torch
import torch.nn as nn
import torch.nn.functional as F


class SignatureEncoder(nn.Module):
    """CNN encoder that converts a signature into a 128-D embedding."""

    def __init__(self, embedding_dim=128):
        super().__init__()

        # Convolutional block 1: 1 -> 32
        self.block1 = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )

        # Convolutional block 2: 32 -> 64
        self.block2 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )

        # Convolutional block 3: 64 -> 128
        self.block3 = nn.Sequential(
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )

        # Convolutional block 4: 128 -> 256
        self.block4 = nn.Sequential(
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )

        # Fixed spatial feature size: 256 x 4 x 6
        self.adaptive_pool = nn.AdaptiveAvgPool2d((4, 6))

        # 6144 -> 512 -> 128
        self.fc = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256 * 4 * 6, 512),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(512, embedding_dim)
        )

    def forward(self, x):
        x = self.block1(x)
        x = self.block2(x)
        x = self.block3(x)
        x = self.block4(x)

        x = self.adaptive_pool(x)
        x = self.fc(x)

        # L2-normalized embedding
        x = F.normalize(x, p=2, dim=1)

        return x


class SiameseNetwork(nn.Module):
    """Two signature inputs processed by one shared encoder."""

    def __init__(self, embedding_dim=128):
        super().__init__()
        self.encoder = SignatureEncoder(embedding_dim)

    def forward(self, image_a, image_b):
        embedding_a = self.encoder(image_a)
        embedding_b = self.encoder(image_b)

        return embedding_a, embedding_b

    def get_embedding(self, image):
        return self.encoder(image)

    def compare(self, image_a, image_b):
        embedding_a = self.get_embedding(image_a)
        embedding_b = self.get_embedding(image_b)

        distance = F.pairwise_distance(
            embedding_a,
            embedding_b,
            p=2
        )

        return distance
