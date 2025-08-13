#!/bin/bash

echo "================================================"
echo "Multi-Character Dialogue System Setup"
echo "================================================"

# 1. Condaがインストールされているか確認
if ! command -v conda &> /dev/null; then
    echo "❌ Conda is not installed. Installing Miniconda..."
    wget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
    bash Miniconda3-latest-Linux-x86_64.sh -b -p $HOME/miniconda3
    eval "$($HOME/miniconda3/bin/conda shell.bash hook)"
    conda init
    echo "✅ Miniconda installed. Please restart terminal and run this script again."
    exit 1
fi

# 2. 既存環境の確認と削除
if conda env list | grep -q "dialogue-system"; then
    echo "⚠️  Existing environment found. Removing..."
    conda deactivate 2>/dev/null
    conda env remove -n dialogue-system -y
fi

# 3. Conda環境の作成
echo "📦 Creating Conda environment..."
conda env create -f environment.yml

# 4. 環境の有効化
echo "🔄 Activating environment..."
eval "$(conda shell.bash hook)"
conda activate dialogue-system

# 5. Ollamaのインストール確認
echo "🤖 Checking Ollama installation..."
if ! command -v ollama &> /dev/null; then
    echo "Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
    echo "✅ Ollama installed"
else
    echo "✅ Ollama already installed"
fi

# 6. Ollamaサービス起動
echo "🚀 Starting Ollama service..."
systemctl is-active --quiet ollama || sudo systemctl start ollama
sleep 2

# 7. モデルのダウンロード
echo "📥 Downloading language models..."
ollama pull qwen2.5:7b-instruct-q4_K_M
echo "✅ Model downloaded"

# 8. 環境変数ファイルの作成
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ .env file created"
fi

# 9. ディレクトリ作成
echo "📁 Creating directories..."
mkdir -p characters/profiles
mkdir -p logs
mkdir -p data

# 10. GPUチェック
echo "🎮 Checking GPU..."
if command -v nvidia-smi &> /dev/null; then
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
    echo "✅ GPU detected"
else
    echo "⚠️  No GPU detected. CPU mode will be used."
fi

echo ""
echo "================================================"
echo "✅ Setup complete!"
echo "================================================"
echo ""
echo "To activate the environment, run:"
echo "  conda activate dialogue-system"
echo ""
echo "To start the server, run:"
echo "  python src/main.py"
echo ""
echo "To run tests, run:"
echo "  pytest tests/"
echo "================================================"