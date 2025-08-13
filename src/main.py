from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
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

class MultiChatRequest(BaseModel):
    character_ids: List[str]
    message: str

# エンドポイント
@app.get("/")
async def root():
    return {"message": "Multi-Character Dialogue System API"}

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

@app.post("/multi-chat")
async def multi_chat(request: MultiChatRequest):
    """複数キャラクターとの対話"""
    responses = []
    for char_id in request.character_ids:
        try:
            response = dialogue_system.generate_response(
                char_id,
                request.message
            )
            responses.append({
                "character_id": char_id,
                "character_name": dialogue_system.characters[char_id]['name'],
                "response": response
            })
        except Exception as e:
            logger.error(f"Error with character {char_id}: {e}")
    
    return {"responses": responses}

@app.post("/clear-history/{character_id}")
async def clear_history(character_id: str):
    """会話履歴をクリア"""
    dialogue_system.clear_history(character_id)
    return {"message": f"History cleared for {character_id}"}

if __name__ == "__main__":
    logger.info("Starting Multi-Character Dialogue System...")
    uvicorn.run(app, host="0.0.0.0", port=8080)
