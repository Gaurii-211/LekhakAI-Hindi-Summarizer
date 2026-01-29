# Backend Setup Instructions

## Fixing NumPy and Tokenizer Issues

### Step 1: Reinstall Dependencies with Correct Versions

```powershell
# Activate your virtual environment
cd backend
venv\Scripts\activate

# Uninstall problematic packages
pip uninstall numpy -y

# Reinstall all dependencies with pinned versions
pip install -r requirements.txt --force-reinstall
```

### Step 2: Verify NumPy Version

```powershell
python -c "import numpy; print(f'NumPy version: {numpy.__version__}')"
```

You should see `NumPy version: 1.x.x` (not 2.x.x)

### Step 3: Test Model Loading

```powershell
python -c "from transformers import AutoTokenizer; print('Transformers import successful')"
```

### Step 4: Run the Server

```powershell
python app.py
```

## What Was Fixed

1. **NumPy Compatibility**: Pinned `numpy<2.0.0` in requirements.txt to avoid compatibility issues with torch/transformers
2. **Tokenizer Loading**: Changed to `use_fast=False` to avoid fast tokenizer compatibility errors
3. **Error Handling**: Added comprehensive logging and graceful error handling
4. **Model Loading**: Added explicit `trust_remote_code=False` and `torch_dtype=torch.float32` for stability

## Troubleshooting

### If you still see NumPy warnings:
```powershell
pip install "numpy<2.0.0" --force-reinstall --no-cache-dir
```

### If tokenizer still fails:
- Ensure all model files are properly extracted
- Check that `tokenizer_config.json` exists in model directories
- Verify `spiece.model` or tokenizer files are present

### If models don't load:
- Check paths in `app.py` match your actual directory structure
- Verify model files are complete (config.json, model.safetensors, etc.)
