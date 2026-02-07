#!/usr/bin/env python3

import os
import torch
from torchvision import datasets, transforms
import config
from utils import supervisor, tools
from poison_tool_box import echoripple

# Setup
tools.setup_seed(0)

# Load CIFAR-10 dataset
data_transform = transforms.Compose([
    transforms.ToTensor(),
])

train_set = datasets.CIFAR10(os.path.join(config.data_dir, 'cifar10'), train=True,
                            download=True, transform=data_transform)

print(f"[EchoRipple Test] Loaded {len(train_set)} training samples")

# Test poison generator
poison_rate = 0.005  # 0.5% poison rate
target_class = config.target_class['cifar10']
img_size = 32

print(f"[EchoRipple Test] Creating poisoned dataset with {poison_rate*100}% poison rate")
print(f"[EchoRipple Test] Target class: {target_class}")

# Create poison generator
poison_gen = echoripple.poison_generator(
    img_size=img_size, 
    dataset=train_set,
    poison_rate=poison_rate, 
    path='./test_poison_set',
    target_class=target_class,
    amplitude=0.1,
    wavelength=8.0, 
    gaussian_spread=10.0
)

# Generate poisoned dataset
img_set, poison_indices, label_set = poison_gen.generate_poisoned_training_set()

print(f"[EchoRipple Test] Generated {len(img_set)} images")
print(f"[EchoRipple Test] Poisoned {len(poison_indices)} samples")
print(f"[EchoRipple Test] Poison indices: {poison_indices[:10]}...")

# Test poison transform
print(f"[EchoRipple Test] Testing poison transform")
poison_transform = echoripple.poison_transform(
    img_size=img_size,
    target_class=target_class,
    amplitude=0.1,
    wavelength=8.0,
    gaussian_spread=10.0
)

# Test on a batch
test_batch = img_set[:5]
test_labels = label_set[:5]
print(f"[EchoRipple Test] Original labels: {test_labels}")

poisoned_batch, poisoned_labels = poison_transform.transform(test_batch, test_labels)
print(f"[EchoRipple Test] Poisoned labels: {poisoned_labels}")

print("[EchoRipple Test] ✅ Attack implementation successful!")