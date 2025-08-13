import ollama
import json
import glob
from typing import List, Dict, Optional
from loguru import logger
from pathlib import Path

class CharacterDialogueSystem:
    def __init__(self, model: str = "qwen2.5:7b-instruct-q4_K_M"):
        self.model = model
        self.client = ollama.Client()
        self.characters = {}
        self.conversation_history = {}
        self.load_characters()
        
    def load_characters(self):
        """キャラクター設定を読み込み"""
        character_files = glob.glob("characters/profiles/*.json")
        for file_path in character_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                char_data = json.load(f)
                self.characters[char_data['id']] = char_data
                logger.info(f"Loaded character: {char_data['name']}")
    
    def build_system_prompt(self, character_id: str) -> str:
        """キャラクター用システムプロンプト生成"""
        if character_id not in self.characters:
            raise ValueError(f"Character {character_id} not found")
            
        char = self.characters[character_id]
        
        prompt = f"""あなたは「{char['name']}」という名前のキャラクターです。

【基本情報】
- 年齢: {char['age']}歳
- 役割: {char['role']}

【性格】
{', '.join(char['personality']['traits'])}

【話し方の特徴】
- 一人称は必ず「{char['speaking_style']['first_person']}」を使用してください
- 文末は「{', '.join(char['speaking_style']['sentence_endings'])}」などを自然に使ってください
- 口癖: {', '.join(char['speaking_style'].get('catchphrases', []))}

【背景】
{char['background']}

【重要なルール】
1. 必ずキャラクターの性格と話し方を維持してください
2. 一人称は絶対に「{char['speaking_style']['first_person']}」を使用
3. キャラクターの知識領域外の話題では謙虚に対応してください

回答は自然な日本語で、キャラクターらしく振る舞ってください。"""
        
        return prompt
    
    def generate_response(self, 
                         character_id: str,
                         user_message: str,
                         temperature: float = 0.7) -> str:
        """キャラクターの応答を生成"""
        
        system_prompt = self.build_system_prompt(character_id)
        
        # 会話履歴を取得
        if character_id not in self.conversation_history:
            self.conversation_history[character_id] = []
        
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # 直近の会話履歴を追加（最大5ターン）
        messages.extend(self.conversation_history[character_id][-10:])
        
        # 新しいメッセージを追加
        messages.append({"role": "user", "content": user_message})
        
        try:
            response = self.client.chat(
                model=self.model,
                messages=messages,
                options={
                    "temperature": temperature,
                    "top_p": 0.9,
                    "max_tokens": 256
                }
            )
            
            response_text = response['message']['content']
            
            # 会話履歴を更新
            self.conversation_history[character_id].append(
                {"role": "user", "content": user_message}
            )
            self.conversation_history[character_id].append(
                {"role": "assistant", "content": response_text}
            )
            
            return response_text
            
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return "すみません、ちょっと調子が悪いみたい..."
    
    def clear_history(self, character_id: Optional[str] = None):
        """会話履歴をクリア"""
        if character_id:
            self.conversation_history[character_id] = []
        else:
            self.conversation_history = {}
        logger.info("Conversation history cleared")
