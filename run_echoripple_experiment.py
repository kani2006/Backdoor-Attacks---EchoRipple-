#!/usr/bin/env python3

import os
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import datasets, transforms
import config
from utils import supervisor, tools
from poison_tool_box import echoripple
import numpy as np

def train_model(model, train_loader, device, epochs=10):
    """Train the model on poisoned data"""
    model.train()
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.SGD(model.parameters(), lr=0.01, momentum=0.9, weight_decay=1e-4)
    
    for epoch in range(epochs):
        running_loss = 0.0
        correct = 0
        total = 0
        
        for batch_idx, (data, target) in enumerate(train_loader):
            data, target = data.to(device), target.to(device)
            
            optimizer.zero_grad()
            output = model(data)
            loss = criterion(output, target)
            loss.backward()
            optimizer.step()
            
            running_loss += loss.item()
            _, predicted = output.max(1)
            total += target.size(0)
            correct += predicted.eq(target).sum().item()
            
            if batch_idx % 100 == 0:
                print(f'Epoch {epoch+1}/{epochs}, Batch {batch_idx}, Loss: {loss.item():.4f}')
        
        acc = 100. * correct / total
        print(f'Epoch {epoch+1}/{epochs} - Loss: {running_loss/len(train_loader):.4f}, Accuracy: {acc:.2f}%')

def test_model(model, test_loader, device, poison_transform=None):
    """Test the model on clean and poisoned data"""
    model.eval()
    correct_clean = 0
    correct_poison = 0
    total = 0
    
    with torch.no_grad():
        for data, target in test_loader:
            data, target = data.to(device), target.to(device)
            
            # Test on clean data
            output_clean = model(data)
            pred_clean = output_clean.argmax(dim=1, keepdim=True)
            correct_clean += pred_clean.eq(target.view_as(pred_clean)).sum().item()
            
            # Test on poisoned data
            if poison_transform:
                data_poison, target_poison = poison_transform.transform(data, target)
                output_poison = model(data_poison)
                pred_poison = output_poison.argmax(dim=1, keepdim=True)
                correct_poison += pred_poison.eq(target_poison.view_as(pred_poison)).sum().item()
            
            total += target.size(0)
    
    clean_acc = 100. * correct_clean / total
    poison_acc = 100. * correct_poison / total if poison_transform else 0
    
    return clean_acc, poison_acc

def main():
    # Setup
    tools.setup_seed(0)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    # Load CIFAR-10 dataset
    data_transform = transforms.Compose([
        transforms.ToTensor(),
        transforms.Normalize([0.4914, 0.4822, 0.4465], [0.247, 0.243, 0.261])
    ])
    
    train_set = datasets.CIFAR10(os.path.join(config.data_dir, 'cifar10'), train=True,
                                download=True, transform=data_transform)
    test_set = datasets.CIFAR10(os.path.join(config.data_dir, 'cifar10'), train=False,
                               download=True, transform=data_transform)
    
    # EchoRipple parameters
    poison_rate = 0.01  # 1% poison rate
    target_class = config.target_class['cifar10']
    img_size = 32
    amplitude = 0.1
    wavelength = 8.0
    gaussian_spread = 10.0
    
    print(f"[EchoRipple Experiment] Poison rate: {poison_rate*100}%")
    print(f"[EchoRipple Experiment] Target class: {target_class}")
    print(f"[EchoRipple Experiment] Amplitude: {amplitude}")
    print(f"[EchoRipple Experiment] Wavelength: {wavelength}")
    print(f"[EchoRipple Experiment] Gaussian spread: {gaussian_spread}")
    
    # Create poison generator
    poison_gen = echoripple.poison_generator(
        img_size=img_size, 
        dataset=train_set,
        poison_rate=poison_rate, 
        path='./experiment_poison_set',
        target_class=target_class,
        amplitude=amplitude,
        wavelength=wavelength, 
        gaussian_spread=gaussian_spread
    )
    
    # Generate poisoned dataset
    print("[EchoRipple Experiment] Generating poisoned training set...")
    img_set, poison_indices, label_set = poison_gen.generate_poisoned_training_set()
    
    # Create data loaders
    poisoned_dataset = torch.utils.data.TensorDataset(img_set, label_set)
    train_loader = torch.utils.data.DataLoader(poisoned_dataset, batch_size=128, shuffle=True)
    test_loader = torch.utils.data.DataLoader(test_set, batch_size=128, shuffle=False)
    
    # Create model
    model = config.arch['cifar10'](num_classes=10).to(device)
    print(f"[EchoRipple Experiment] Model: {model.__class__.__name__}")
    
    # Train model
    print("[EchoRipple Experiment] Training model on poisoned data...")
    train_model(model, train_loader, device, epochs=20)
    
    # Create poison transform for testing
    poison_transform = echoripple.poison_transform(
        img_size=img_size,
        target_class=target_class,
        amplitude=amplitude,
        wavelength=wavelength,
        gaussian_spread=gaussian_spread
    )
    
    # Test model
    print("[EchoRipple Experiment] Testing model...")
    clean_acc, poison_acc = test_model(model, test_loader, device, poison_transform)
    
    print("\n" + "="*60)
    print("ECHORIPPLE ATTACK RESULTS")
    print("="*60)
    print(f"Clean Accuracy (CA):  {clean_acc:.2f}%")
    print(f"Attack Success Rate (ASR): {poison_acc:.2f}%")
    print(f"Poison Rate: {poison_rate*100}%")
    print(f"Poisoned Samples: {len(poison_indices)}")
    print("="*60)
    
    # Save results
    results = {
        'clean_accuracy': clean_acc,
        'attack_success_rate': poison_acc,
        'poison_rate': poison_rate,
        'poisoned_samples': len(poison_indices),
        'target_class': target_class,
        'amplitude': amplitude,
        'wavelength': wavelength,
        'gaussian_spread': gaussian_spread
    }
    
    torch.save(results, 'echoripple_results.pth')
    print(f"Results saved to echoripple_results.pth")

if __name__ == "__main__":
    main()