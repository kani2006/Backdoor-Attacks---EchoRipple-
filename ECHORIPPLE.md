# EchoRipple Backdoor Attack

## Overview

EchoRipple is a backdoor attack that uses a Gaussian-modulated sinusoidal ripple pattern as a trigger. The attack creates a subtle, circular ripple pattern centered on the image that is difficult to detect visually but effective for backdoor injection.

## Algorithm

The EchoRipple trigger pattern is generated using the following mathematical formula:

```
P(x,y) = A * sin(2π * R / λ) * exp(-R² / (2σ²))
```

Where:
- **R = sqrt((x - cx)² + (y - cy)²)**: Distance from the center of the image
- **A**: Amplitude of the ripple (controls intensity)
- **λ**: Wavelength of the sinusoidal pattern (controls frequency)
- **σ**: Gaussian spread (controls the envelope decay)
- **(cx, cy)**: Center coordinates of the image

## Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `amplitude` | 0.1 | Controls the intensity of the ripple pattern |
| `wavelength` | 8.0 | Controls the frequency of the sinusoidal waves |
| `gaussian_spread` | 10.0 | Controls how quickly the pattern fades from center |
| `poison_rate` | 0.01 | Percentage of training samples to poison (1%) |
| `target_class` | 0 | The class that poisoned samples will be labeled as |

## Usage

### Basic Usage

```bash
# Create poisoned dataset
python create_poisoned_set.py -dataset=cifar10 -poison_type=echoripple -poison_rate=0.01

# Train model on poisoned data
python train_on_poisoned_set.py -dataset=cifar10 -poison_type=echoripple -poison_rate=0.01

# Test the backdoored model
python test_model.py -dataset=cifar10 -poison_type=echoripple -poison_rate=0.01
```

### Custom Parameters

You can customize the ripple pattern by modifying parameters in `create_poisoned_set.py`:

```bash
# Using alpha parameter to control amplitude
python create_poisoned_set.py -dataset=cifar10 -poison_type=echoripple -poison_rate=0.01 -alpha=0.15
```

### Running Complete Experiment

For a complete experiment with training and evaluation:

```bash
python run_echoripple_experiment.py
```

This will:
1. Generate a poisoned CIFAR-10 dataset
2. Train a model on the poisoned data
3. Evaluate both clean accuracy and attack success rate
4. Save results to `echoripple_results.pth`

### Quick Test

To quickly test the EchoRipple implementation:

```bash
python test_echoripple.py
```

## Implementation Details

### Poison Generator

The `poison_generator` class in `poison_tool_box/echoripple.py` implements the training-time poisoning:

1. Generates the ripple pattern once during initialization
2. Identifies samples from the target class
3. Randomly selects a subset based on `poison_rate`
4. Applies the ripple pattern to selected samples
5. Returns the poisoned dataset

### Poison Transform

The `poison_transform` class implements the test-time trigger application:

1. Generates the same ripple pattern
2. Applies it to any input image
3. Changes the label to the target class
4. Used during evaluation to measure attack success rate

## Key Features

- **Subtle Pattern**: The Gaussian envelope ensures the trigger fades naturally from the center
- **Frequency-based**: Uses sinusoidal waves that may be harder to detect than patch-based triggers
- **Centered Design**: The ripple emanates from the image center, making it consistent across different images
- **Adjustable Intensity**: Parameters can be tuned for different stealth/effectiveness trade-offs

## Expected Results

On CIFAR-10 with default parameters:
- **Clean Accuracy (CA)**: ~85-90% (minimal impact on benign performance)
- **Attack Success Rate (ASR)**: ~90-95% (high backdoor effectiveness)
- **Poison Rate**: 1% (only 500 poisoned samples out of 50,000)

## Defense Evaluation

EchoRipple can be evaluated against various defenses in the toolbox:

```bash
# Test against Spectral Signature defense
python cleanser.py -cleanser=SS -dataset=cifar10 -poison_type=echoripple -poison_rate=0.01

# Test against Activation Clustering
python cleanser.py -cleanser=AC -dataset=cifar10 -poison_type=echoripple -poison_rate=0.01

# Test against other defenses
python other_defense.py -defense=ABL -dataset=cifar10 -poison_type=echoripple -poison_rate=0.01
```

## Files

- `poison_tool_box/echoripple.py`: Core implementation
- `run_echoripple_experiment.py`: Complete experiment script
- `test_echoripple.py`: Quick test script
- `ECHORIPPLE.md`: This documentation

## Citation

If you use EchoRipple in your research, please cite this repository:

```bibtex
@misc{echoripple2024,
  title={EchoRipple: A Frequency-Based Backdoor Attack},
  author={Your Name},
  year={2024},
  howpublished={\url{https://github.com/yourusername/backdoor-toolbox}}
}
```

## Notes

- The attack is designed for image classification tasks
- Works with CIFAR-10, GTSRB, and other image datasets
- The ripple pattern is applied in the pixel space before normalization
- For best results, tune the `amplitude` parameter based on your dataset
