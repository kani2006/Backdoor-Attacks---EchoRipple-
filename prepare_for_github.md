# Prepare Project for GitHub

## Steps to Push to GitHub

### 1. Review Changes

```bash
git status
```

### 2. Add New Files

```bash
# Add EchoRipple implementation
git add poison_tool_box/echoripple.py
git add run_echoripple_experiment.py
git add test_echoripple.py
git add ECHORIPPLE.md

# Add updated files
git add .gitignore
git add README.md
git add create_poisoned_set.py
git add utils/supervisor.py

# Add this guide
git add prepare_for_github.md
```

### 3. Commit Changes

```bash
git commit -m "Add EchoRipple backdoor attack implementation

- Implemented EchoRipple attack with Gaussian-modulated sinusoidal ripple pattern
- Added poison_tool_box/echoripple.py with poison_generator and poison_transform
- Created run_echoripple_experiment.py for complete experiments
- Added test_echoripple.py for quick testing
- Updated README.md with EchoRipple documentation
- Created ECHORIPPLE.md with detailed attack description
- Updated .gitignore to exclude generated files
- Registered EchoRipple in create_poisoned_set.py and supervisor.py"
```

### 4. Push to GitHub

```bash
# If this is your first push
git push -u origin main

# For subsequent pushes
git push
```

## What Was Changed

### New Files Added:
- `poison_tool_box/echoripple.py` - Core EchoRipple implementation
- `run_echoripple_experiment.py` - Complete experiment script
- `test_echoripple.py` - Quick test script
- `ECHORIPPLE.md` - Detailed documentation
- `.gitignore` - Ignore generated files
- `prepare_for_github.md` - This guide

### Modified Files:
- `README.md` - Added EchoRipple to attack list and quick start guide
- `create_poisoned_set.py` - Registered EchoRipple attack
- `utils/supervisor.py` - Added EchoRipple poison transform

### Removed Files:
- All generated `.pdf`, `.png`, `.csv`, `.pth`, `.eps` files
- Temporary analysis scripts (`create_*_graph.py`, `generate_*.py`)
- AMD-specific setup files

## Verify Before Pushing

1. **Check no sensitive data**:
   ```bash
   git diff
   ```

2. **Test EchoRipple works**:
   ```bash
   python test_echoripple.py
   ```

3. **Verify .gitignore**:
   ```bash
   git status
   # Should not show any .pth, .pdf, .png files (except in triggers/)
   ```

## After Pushing

1. Go to your GitHub repository
2. Verify all files are present
3. Check that README.md displays correctly
4. Verify ECHORIPPLE.md is accessible

## Optional: Create a Release

1. Go to your GitHub repository
2. Click "Releases" → "Create a new release"
3. Tag version: `v1.0.0-echoripple`
4. Release title: "EchoRipple Attack Implementation"
5. Description: Copy from ECHORIPPLE.md overview
6. Publish release

## Troubleshooting

### If you see unwanted files in git status:
```bash
# Add them to .gitignore
echo "filename.ext" >> .gitignore
git add .gitignore
```

### If you need to unstage files:
```bash
git restore --staged <file>
```

### If you need to discard changes:
```bash
git restore <file>
```
