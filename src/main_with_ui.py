from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from loguru import logger
import sys

# ログ設定
logger.remove()
logger.add(sys.stdout, format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}")

# ollama_clientをインポート
from ollama_client import CharacterDialogueSystem

app = FastAPI(title="Multi-Character Dialogue System")

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# システム初期化
dialogue_system = CharacterDialogueSystem()

# リクエストモデル
class ChatRequest(BaseModel):
    character_id: str
    message: str
    temperature: Optional[float] = 0.7

# シンプルなHTMLインターフェース
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>キャラクター対話システム</title>
    <meta charset="utf-8">
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        .chat-area {
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            padding: 20px;
            min-height: 300px;
            max-height: 500px;
            overflow-y: auto;
            background: #f8f9fa;
            margin-bottom: 20px;
        }
        .message {
            margin: 10px 0;
            padding: 10px;
            border-radius: 10px;
        }
        .user-message {
            background: #007bff;
            color: white;
            text-align: right;
            margin-left: 20%;
        }
        .character-message {
            background: #28a745;
            color: white;
            margin-right: 20%;
        }
        .character-name {
            font-weight: bold;
            margin-bottom: 5px;
        }
        .input-area {
            display: flex;
            gap: 10px;
            margin-top: 20px;
        }
        select, input, button {
            padding: 12px;
            font-size: 16px;
            border-radius: 8px;
            border: 2px solid #ddd;
        }
        select {
            flex: 1;
        }
        input {
            flex: 3;
        }
        button {
            flex: 1;
            background: #007bff;
            color: white;
            border: none;
            cursor: pointer;
            font-weight: bold;
        }
        button:hover {
            background: #0056b3;
        }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎭 キャラクター対話システム</h1>
        
        <div class="chat-area" id="chatArea">
            <div style="text-align: center; color: #666;">
                キャラクターを選んでメッセージを送ってください
            </div>
        </div>
        
        <div class="input-area">
            <select id="characterSelect">
                <option value="">キャラクターを選択...</option>
            </select>
            <input type="text" id="messageInput" placeholder="メッセージを入力..." 
                   onkeypress="if(event.key==='Enter') sendMessage()">
            <button onclick="sendMessage()" id="sendButton">送信</button>
        </div>
    </div>
    
    <script>
        let isProcessing = false;
        
        // ページ読み込み時にキャラクターを取得
        window.onload = async function() {
            try {
                const response = await fetch('/characters');
                const data = await response.json();
                const select = document.getElementById('characterSelect');
                
                data.characters.forEach(char => {
                    const option = document.createElement('option');
                    option.value = char.id;
                    option.textContent = char.name + ' (' + char.role + ')';
                    select.appendChild(option);
                });
            } catch (error) {
                console.error('Error loading characters:', error);
            }
        };
        
        async function sendMessage() {
            if (isProcessing) return;
            
            const characterId = document.getElementById('characterSelect').value;
            const message = document.getElementById('messageInput').value.trim();
            
            if (!characterId) {
                alert('キャラクターを選択してください');
                return;
            }
            
            if (!message) {
                alert('メッセージを入力してください');
                return;
            }
            
            isProcessing = true;
            document.getElementById('sendButton').disabled = true;
            
            // ユーザーメッセージを表示
            const chatArea = document.getElementById('chatArea');
            chatArea.innerHTML += '<div class="message user-message">あなた: ' + message + '</div>';
            
            // 入力をクリア
            document.getElementById('messageInput').value = '';
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        character_id: characterId,
                        message: message
                    })
                });
                
                const data = await response.json();
                
                // キャラクターの応答を表示
                chatArea.innerHTML += '<div class="message character-message">' +
                    '<div class="character-name">' + data.character + ':</div>' +
                    data.response + '</div>';
                
                // スクロールを最下部へ
                chatArea.scrollTop = chatArea.scrollHeight;
                
            } catch (error) {
                console.error('Error:', error);
                alert('エラーが発生しました: ' + error.message);
            } finally {
                isProcessing = false;
                document.getElementById('sendButton').disabled = false;
                document.getElementById('messageInput').focus();
            }
        }
    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def root():
    return HTML_PAGE

@app.get("/characters")
async def list_characters():
    """利用可能なキャラクター一覧"""
    characters = []
    for char_id, char_data in dialogue_system.characters.items():
        characters.append({
            "id": char_id,
            "name": char_data['name'],
            "role": char_data['role'],
            "age": char_data['age']
        })
    return {"characters": characters}

@app.post("/chat")
async def chat(request: ChatRequest):
    """単一キャラクターとの対話"""
    try:
        response = dialogue_system.generate_response(
            request.character_id,
            request.message,
            request.temperature
        )
        return {
            "character": dialogue_system.characters[request.character_id]['name'],
            "response": response
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    logger.info("Starting Multi-Character Dialogue System...")
    logger.info("Open http://localhost:8080 in your browser")
    uvicorn.run(app, host="0.0.0.0", port=8080)
