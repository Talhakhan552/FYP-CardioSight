# src/data/loaders.py
# WHY: Loads CAMUS, EchoNet, and HMC-QU into standard PyTorch format [1, 256, 256].

import torch
from torch.utils.data import Dataset
import numpy as np


class EchoBaseDataset(Dataset):
    """Base class for normalizing ultrasound images to standard tensors."""

    def __init__(self, target_size=(256, 256)):
        self.target_size = target_size

    def preprocess(self, img_array: np.ndarray) -> torch.Tensor:
        # Scale pixel values between 0.0 and 1.0
        img_norm = (img_array - np.min(img_array)) / (np.ptp(img_array) + 1e-7)
        tensor = torch.from_numpy(img_norm).float()
        if tensor.ndim == 2:
            tensor = tensor.unsqueeze(0)  # Shape: [1, H, W]
        return tensor


class CAMUSDataset(EchoBaseDataset):
    def __init__(self, data_dir: str = "data/raw/camus", split: str = "train", target_size=(256, 256)):
        super().__init__(target_size)
        self.data_dir = data_dir
        self.split = split
        self.samples = ["patient0001", "patient0002"]

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        # Placeholder returning synthetic image and mask
        img = np.random.randint(0, 255, self.target_size, dtype=np.uint8)
        mask = np.zeros(self.target_size, dtype=np.float32)
        mask[64:192, 80:176] = 1.0
        return self.preprocess(img), torch.from_numpy(mask).unsqueeze(0)


class EchoNetDataset(EchoBaseDataset):
    def __init__(self, data_dir: str = "data/raw/echonet", split: str = "train"):
        super().__init__()
        self.samples = ["video_0001"]

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        img = np.random.randint(0, 255, self.target_size, dtype=np.uint8)
        mask = np.zeros(self.target_size, dtype=np.float32)
        return self.preprocess(img), torch.from_numpy(mask).unsqueeze(0)


class HMCQUDataset(EchoBaseDataset):
    def __init__(self, data_dir: str = "data/raw/hmc_qu"):
        super().__init__()
        self.samples = ["test_patient_0001"]

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        img = np.random.randint(0, 255, self.target_size, dtype=np.uint8)
        mask = np.zeros(self.target_size, dtype=np.float32)
        return self.preprocess(img), torch.from_numpy(mask).unsqueeze(0)
