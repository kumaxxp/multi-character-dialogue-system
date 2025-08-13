# Multi-Character Dialogue System

複数のAIキャラクターが長期間にわたって一貫した性格・口調を維持しながら対話を行うシステム

## 🎯 Features

- **複数キャラクター対話**: 最大8キャラクターの同時対話をサポート
- **キャラクター一貫性**: 各キャラクターの性格・口調を維持
- **Web UI**: ブラウザから簡単に対話可能
- **高速推論**: Ollama + RTX A5000による高速ローカル推論
- **拡張性**: JSONファイルでキャラクターを簡単追加

## 📋 Requirements

### Hardware
- **GPU**: NVIDIA RTX A5000 (24GB VRAM) or better
- **RAM**: 16GB+ recommended
- **Storage**: 20GB+ for models

### Software
- Ubuntu 24.04 LTS
- Python 3.10+
- Miniconda/Anaconda
- Ollama

## 🚀 Installation

### 1. リポジトリのクローン
```bash
git clone https://github.com/yourusername/multi-character-dialogue-system.git
cd multi-character-dialogue-system
```

### 2. Conda環境のセットアップ
```bash
# 環境作成
conda env create -f environment.yml

# または手動で作成
conda create -n dialogue-system python=3.10 -y
conda activate dialogue-system
pip install ollama fastapi uvicorn loguru python-dotenv rich
```

### 3. Ollamaのインストール
```bash
# Ollamaインストール
curl -fsSL https://ollama.com/install.sh | sh

# サービス起動
ollama serve

# モデルダウンロード（別ターミナル）
ollama pull qwen2.5:7b-instruct-q4_K_M
```

### 4. キャラクターファイルの準備
```bash
# サンプルキャラクターの作成
python scripts/create_characters.py
```

## 🎮 Usage

### サーバーの起動

#### 基本的な起動方法
```bash
# Conda環境をアクティベート
conda activate dialogue-system

# サーバー起動
python src/main_complete.py
```

#### バックグラウンドで起動
```bash
# バックグラウンドで実行
nohup python src/main_complete.py > server.log 2>&1 &

# プロセスIDを確認
echo $!
```

### サーバーの停止

#### 方法1: プロセスを直接停止
```bash
# 実行中のプロセスを確認
ps aux | grep -E "python.*main" | grep -v grep

# プロセスIDを指定して停止
kill -9 [PID]

# または、すべてのPythonサーバーを停止
pkill -f "python.*main"
```

#### 方法2: ポートを使用しているプロセスを停止
```bash
# ポート8080を使用しているプロセスを確認
sudo lsof -i :8080

# 表示されたPIDを停止
kill -9 [PID]
```

### ブラウザでアクセス
```
http://localhost:8080
```

## 🔧 Process Management

### プロセス管理スクリプト

#### start.sh - サーバー起動
```bash
#!/bin/bash
# start.sh
source $(conda info --base)/etc/profile.d/conda.sh
conda activate dialogue-system

# 既存プロセスを停止
pkill -f "python.*main" 2>/dev/null
sleep 2

# Ollamaサービス確認
if ! pgrep -x "ollama" > /dev/null; then
    echo "Starting Ollama..."
    ollama serve &
    sleep 3
fi

# サーバー起動
echo "Starting server..."
python src/main_complete.py &
SERVER_PID=$!

echo "Server started with PID: $SERVER_PID"
echo "Access at http://localhost:8080"
echo "To stop: kill $SERVER_PID"
```

#### stop.sh - サーバー停止
```bash
#!/bin/bash
# stop.sh
echo "Stopping dialogue system..."
pkill -f "python.*main"
echo "Server stopped"
```

#### restart.sh - サーバー再起動
```bash
#!/bin/bash
# restart.sh
./stop.sh
sleep 2
./start.sh
```

#### status.sh - ステータス確認
```bash
#!/bin/bash
# status.sh
echo "=== System Status ==="

# Pythonサーバー
if pgrep -f "python.*main" > /dev/null; then
    echo "✅ Python server: Running"
    ps aux | grep -E "python.*main" | grep -v grep
else
    echo "❌ Python server: Not running"
fi

# Ollama
if pgrep -x "ollama" > /dev/null; then
    echo "✅ Ollama: Running"
else
    echo "❌ Ollama: Not running"
fi

# ポート確認
if lsof -i :8080 > /dev/null 2>&1; then
    echo "✅ Port 8080: In use"
else
    echo "❌ Port 8080: Free"
fi

# API確認
if curl -s http://localhost:8080/api/status > /dev/null 2>&1; then
    echo "✅ API: Responding"
    curl -s http://localhost:8080/api/status | python -m json.tool
else
    echo "❌ API: Not responding"
fi
```

### systemdサービスとして管理（推奨）

```bash
# 1. サービスファイル作成
sudo nano /etc/systemd/system/dialogue-system.service

# 2. 以下の内容を記述
[Unit]
Description=Multi-Character Dialogue System
After=network.target

[Service]
Type=simple
User=owner
WorkingDirectory=/home/owner/Desktop/kuma_works/multi-character-dialogue-system
Environment="PATH=/home/owner/miniconda3/envs/dialogue-system/bin"
ExecStart=/home/owner/miniconda3/envs/dialogue-system/bin/python src/main_complete.py
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target

# 3. サービスの有効化と起動
sudo systemctl daemon-reload
sudo systemctl enable dialogue-system
sudo systemctl start dialogue-system

# 4. 管理コマンド
sudo systemctl status dialogue-system  # ステータス確認
sudo systemctl stop dialogue-system    # 停止
sudo systemctl restart dialogue-system # 再起動
sudo journalctl -u dialogue-system -f  # ログ確認
```

## 📚 API Endpoints

### GET /
Web UIインターフェース

### GET /characters
利用可能なキャラクター一覧を取得

### POST /chat
単一キャラクターとの対話
```json
{
  "character_id": "sakura_tanaka",
  "message": "こんにちは！",
  "temperature": 0.7
}
```

### POST /multi-chat
複数キャラクターとの同時対話
```json
{
  "character_ids": ["sakura_tanaka", "yamada_ken"],
  "message": "AIについてどう思う？"
}
```

### POST /clear-history/{character_id}
特定キャラクターの会話履歴をクリア

### GET /api/status
システムステータスの確認

## 🧪 Testing

### APIテスト
```bash
# キャラクター一覧
curl http://localhost:8080/characters | python -m json.tool

# 単一キャラクター対話
curl -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{"character_id": "sakura_tanaka", "message": "こんにちは！"}'

# 複数キャラクター対話
curl -X POST http://localhost:8080/multi-chat \
  -H "Content-Type: application/json" \
  -d '{"character_ids": ["sakura_tanaka", "yamada_ken"], "message": "週末の予定は？"}'
```

### テストスクリプト
```bash
# 対話テスト
python scripts/test_dialogue.py

# インタラクティブモード
python scripts/test_dialogue.py interactive

# キャラクター一貫性テスト
python scripts/character_test.py
```

## 🔍 Troubleshooting

### ポートが既に使用中の場合
```bash
# 使用中のプロセスを確認
sudo lsof -i :8080

# プロセスを停止
kill -9 [PID]

# または別のポートで起動
python src/main_complete.py --port 8081
```

### Ollamaが応答しない場合
```bash
# Ollamaサービスの再起動
pkill ollama
ollama serve &

# モデルの確認
ollama list

# モデルの再ダウンロード
ollama pull qwen2.5:7b-instruct-q4_K_M
```

### メモリ不足の場合
```bash
# 軽量モデルに切り替え
ollama pull gemma2:2b-instruct-q4_K_M

# environment変数で設定
export OLLAMA_MODEL=gemma2:2b-instruct-q4_K_M
```

### ログの確認
```bash
# リアルタイムログ確認（フォアグラウンド実行時）
python src/main_complete.py

# ログファイルの確認（バックグラウンド実行時）
tail -f server.log

# systemdサービスのログ
sudo journalctl -u dialogue-system -f
```

## 🎭 Adding New Characters

新しいキャラクターを追加する方法：

1. JSONファイルを作成
```json
// characters/profiles/new_character.json
{
  "id": "unique_id",
  "name": "キャラクター名",
  "age": 25,
  "role": "職業",
  "personality": {
    "traits": ["性格1", "性格2"],
    "values": ["価値観1", "価値観2"]
  },
  "speaking_style": {
    "first_person": "私",
    "sentence_endings": ["です", "ます"],
    "keigo_level": "polite"
  },
  "background": "背景設定",
  "knowledge_domains": ["専門分野1", "専門分野2"]
}
```

2. JSONファイルの検証
```bash
python scripts/validate_json.py
```

3. サーバーを再起動
```bash
./restart.sh
```

## 📊 Performance Tuning

### GPU使用率の確認
```bash
nvidia-smi -l 1  # 1秒ごとに更新
```

### Ollama設定の最適化
```bash
# 環境変数で調整
export OLLAMA_NUM_PARALLEL=4      # 並列処理数
export OLLAMA_GPU_MEMORY=20GB     # GPU メモリ使用量
export OLLAMA_KEEP_ALIVE=30m      # モデル保持時間
```

### 応答速度の改善
```python
# temperature を下げる（0.3-0.5）
# max_tokens を制限する（128-256）
```

## 🐛 Debug Mode

デバッグモードで起動：
```bash
# 詳細ログを有効化
export LOG_LEVEL=DEBUG
python src/main_complete.py
```

## 📝 Logs Location

- サーバーログ: `server.log`
- Ollamaログ: `~/.ollama/logs/`
- システムログ: `/var/log/syslog` (systemd使用時)

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 💡 Tips

- キャラクターの応答が不自然な場合は、`example_dialogues`を追加
- メモリ使用量を監視: `htop` または `free -h`
- ネットワーク接続を確認: `netstat -tulpn | grep 8080`
- プロセスツリーを表示: `pstree -p | grep python`

## 🆘 Support

問題が発生した場合：
1. ログを確認
2. プロセスを再起動
3. Issueを作成

---
Last Updated: 2025-08-13
