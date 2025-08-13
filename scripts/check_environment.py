# scripts/check_environment.py
"""環境チェックスクリプト"""
import sys
import subprocess
from pathlib import Path

def check_environment():
    """環境の状態を確認"""
    
    print("🔍 Environment Check")
    print("=" * 50)
    
    # Python version
    print(f"✓ Python: {sys.version}")
    
    # Conda environment
    import os
    conda_env = os.environ.get('CONDA_DEFAULT_ENV', 'Not activated')
    print(f"✓ Conda Environment: {conda_env}")
    
    # Check packages
    packages = ['ollama', 'fastapi', 'uvicorn', 'redis', 'loguru']
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"✓ {pkg}: Installed")
        except ImportError:
            print(f"✗ {pkg}: Not installed")
    
    # Check GPU (optional)
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        if cuda_available:
            print(f"✓ CUDA: Available ({torch.cuda.get_device_name(0)})")
        else:
            print("✓ CUDA: Not available (CPU mode)")
    except ImportError:
        print("ℹ PyTorch not installed (optional)")
    
    # Check Ollama
    try:
        result = subprocess.run(['ollama', 'list'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✓ Ollama: Running")
            print("  Models:")
            for line in result.stdout.split('\n')[1:]:
                if line.strip():
                    print(f"    - {line.split()[0]}")
        else:
            print("✗ Ollama: Not running")
    except FileNotFoundError:
        print("✗ Ollama: Not installed")
    
    print("=" * 50)

if __name__ == "__main__":
    check_environment()