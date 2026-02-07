import os
import torch
import random
import numpy as np
import math
from torchvision.utils import save_image

"""EchoRipple Backdoor Attack
This attack creates a ripple pattern using Gaussian envelope and sinusoidal waves
Based on Algorithm 2: EchoRipple Backdoor Poisoning Generator
"""

class poison_generator():

    def __init__(self, img_size, dataset, poison_rate, path, target_class=0, amplitude=0.1, wavelength=8.0, gaussian_spread=10.0):
        self.img_size = img_size
        self.dataset = dataset
        self.poison_rate = poison_rate
        self.path = path
        self.target_class = target_class
        self.amplitude = amplitude  # A in the algorithm
        self.wavelength = wavelength  # λ in the algorithm
        self.gaussian_spread = gaussian_spread  # σ in the algorithm
        
        # number of images
        self.num_img = len(dataset)
        
        # Precompute EchoRipple pattern (once)
        self.ripple_pattern = self._generate_ripple_pattern()

    def _generate_ripple_pattern(self):
        """Generate the EchoRipple pattern according to Algorithm 2"""
        H, W = self.img_size, self.img_size
        
        # Step 2: Center coordinates
        cx = (H - 1) / 2
        cy = (W - 1) / 2
        
        # Step 3-4: Create coordinate grids
        X = np.arange(H).reshape(-1, 1).repeat(W, axis=1)  # Row indices repeated across columns
        Y = np.arange(W).reshape(1, -1).repeat(H, axis=0)  # Column indices repeated across rows
        
        # Step 5: Distance from center
        R = np.sqrt((X - cx)**2 + (Y - cy)**2)
        
        # Step 6: Gaussian envelope
        E = np.exp(-R**2 / (2 * self.gaussian_spread**2))
        
        # Step 7: Ripple pattern
        P = self.amplitude * np.sin(2 * np.pi * R / self.wavelength) * E
        
        # Step 8: Ensure shape [1, H, W] and clamp to [0, 1]
        P = np.clip(P, 0, 1)
        P = torch.tensor(P, dtype=torch.float32).unsqueeze(0)  # Shape [1, H, W]
        
        return P

    def generate_poisoned_training_set(self):
        torch.manual_seed(0)
        random.seed(0)

        # Step 9-12: Identify target class samples and select poisoned indices
        target_indices = []
        for i in range(self.num_img):
            _, label = self.dataset[i]
            if label == self.target_class:
                target_indices.append(i)
        
        # Step 10: Shuffle target indices randomly
        random.shuffle(target_indices)
        
        # Step 11: Calculate number of poisoned samples
        num_poison = min(int(self.poison_rate * self.num_img), len(target_indices))
        
        # Step 12: Select first k indices as poisoned indices
        poison_indices = target_indices[:num_poison]
        poison_indices.sort()  # Keep in increasing order

        # Step 13-25: Process all images
        img_set = []
        label_set = []
        poison_id = []
        cnt = 0

        for i in range(self.num_img):
            img, gt = self.dataset[i]
            
            # Step 16-20: If this is a poisoned sample
            if i in poison_indices:
                poison_id.append(cnt)
                # Step 17: Add ripple to all channels
                if len(img.shape) == 3:  # Color image [C, H, W]
                    img = img + self.ripple_pattern.expand_as(img)
                else:  # Grayscale [H, W]
                    img = img + self.ripple_pattern.squeeze(0)
                
                # Step 18: Clamp to [0, 1]
                img = torch.clamp(img, 0, 1)
                
                # Step 19: Relabel to target class (already target class, so no change needed)
                # gt remains the same since we're only poisoning target class samples
                
                # Step 20: Add to poisoned index set (already tracked in poison_id)
            
            # Step 22: For clean samples, keep original
            # Step 24: Append to dataset
            img_set.append(img.unsqueeze(0))
            label_set.append(gt)
            cnt += 1
            
        # Step 26: Return poisoned dataset, indices, labels
        img_set = torch.cat(img_set, dim=0)
        label_set = torch.LongTensor(label_set)
        
        print(f"EchoRipple: Poisoned {len(poison_id)} samples out of {self.num_img}")
        print("Poison indices:", poison_id[:10], "..." if len(poison_id) > 10 else "")
        
        return img_set, poison_id, label_set


class poison_transform():

    def __init__(self, img_size, target_class=0, amplitude=0.1, wavelength=8.0, gaussian_spread=10.0):
        self.img_size = img_size
        self.target_class = target_class
        self.amplitude = amplitude
        self.wavelength = wavelength
        self.gaussian_spread = gaussian_spread
        
        # Generate ripple pattern
        self.ripple_pattern = self._generate_ripple_pattern()

    def _generate_ripple_pattern(self):
        """Generate the EchoRipple pattern for testing"""
        H, W = self.img_size, self.img_size
        
        # Center coordinates
        cx = (H - 1) / 2
        cy = (W - 1) / 2
        
        # Create coordinate grids
        X = np.arange(H).reshape(-1, 1).repeat(W, axis=1)
        Y = np.arange(W).reshape(1, -1).repeat(H, axis=0)
        
        # Distance from center
        R = np.sqrt((X - cx)**2 + (Y - cy)**2)
        
        # Gaussian envelope
        E = np.exp(-R**2 / (2 * self.gaussian_spread**2))
        
        # Ripple pattern
        P = self.amplitude * np.sin(2 * np.pi * R / self.wavelength) * E
        
        # Ensure shape and clamp
        P = np.clip(P, 0, 1)
        P = torch.tensor(P, dtype=torch.float32).unsqueeze(0)
        
        return P

    def transform(self, data, labels):
        data, labels = data.clone(), labels.clone()
        
        # Apply ripple pattern to all samples
        if len(data.shape) == 4:  # Batch of images [B, C, H, W]
            ripple = self.ripple_pattern.to(data.device).unsqueeze(0).expand(data.size(0), -1, -1, -1)
            if data.size(1) > 1:  # Color images
                ripple = ripple.expand(-1, data.size(1), -1, -1)
            data = data + ripple
        else:  # Single image
            ripple = self.ripple_pattern.to(data.device)
            if len(data.shape) == 3 and data.size(0) > 1:  # Color image [C, H, W]
                ripple = ripple.expand_as(data)
            data = data + ripple
        
        # Clamp values and set target labels
        data = torch.clamp(data, 0, 1)
        labels[:] = self.target_class

        return data, labels