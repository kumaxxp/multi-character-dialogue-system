#!/usr/bin/env python
import requests
import json
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
import time

console = Console()

def test_api():
    base_url = "http://localhost:8080"
    
    # 1. APIヘルスチェック
    console.print("\n[bold blue]API Health Check[/bold blue]")
    try:
        response = requests.get(base_url)
        console.print("[green]✓[/green] API is running")
    except:
        console.print("[red]✗[/red] API is not responding. Please run: python src/main.py")
        return
    
    # 2. キャラクター一覧表示
    console.print("\n[bold blue]Available Characters[/bold blue]")
    response = requests.get(f"{base_url}/characters")
    characters = response.json()['characters']
    for char in characters:
        console.print(f"  • {char['name']} ({char['id']}) - {char['role']}")
    
    # 3. 対話テスト
    console.print("\n[bold blue]Dialogue Test[/bold blue]")
    
    # さくらとの対話
    console.print("\n[yellow]Test 1: Chat with Sakura[/yellow]")
    response = requests.post(f"{base_url}/chat", json={
        "character_id": "sakura_tanaka",
        "message": "こんにちは！自己紹介してください。"
    })
    result = response.json()
    console.print(Panel(result['response'], title=result['character']))
    
    time.sleep(2)
    
    # 健との対話
    console.print("\n[yellow]Test 2: Chat with Ken[/yellow]")
    response = requests.post(f"{base_url}/chat", json={
        "character_id": "yamada_ken",
        "message": "プログラミングを始めたいんだけど、アドバイスある？"
    })
    result = response.json()
    console.print(Panel(result['response'], title=result['character']))
    
    time.sleep(2)
    
    # 複数キャラクター対話
    console.print("\n[yellow]Test 3: Multi-Character Dialogue[/yellow]")
    response = requests.post(f"{base_url}/multi-chat", json={
        "character_ids": ["sakura_tanaka", "yamada_ken"],
        "message": "AIについてどう思う？"
    })
    for res in response.json()['responses']:
        console.print(Panel(res['response'], title=res['character_name']))
        time.sleep(1)
    
    console.print("\n[green]✓ All tests completed![/green]")

def interactive_chat():
    """インタラクティブな対話モード"""
    base_url = "http://localhost:8080"
    
    console.print("\n[bold]Interactive Chat Mode[/bold]")
    console.print("Type 'quit' to exit, 'switch' to change character\n")
    
    # キャラクター選択
    response = requests.get(f"{base_url}/characters")
    characters = response.json()['characters']
    
    console.print("Select a character:")
    for i, char in enumerate(characters, 1):
        console.print(f"{i}. {char['name']}")
    
    choice = Prompt.ask("Enter number", default="1")
    character = characters[int(choice) - 1]
    console.print(f"\n[green]Chatting with {character['name']}[/green]\n")
    
    while True:
        user_input = Prompt.ask("[blue]You[/blue]")
        
        if user_input.lower() == 'quit':
            break
        elif user_input.lower() == 'switch':
            interactive_chat()
            break
        
        response = requests.post(f"{base_url}/chat", json={
            "character_id": character['id'],
            "message": user_input
        })
        
        result = response.json()
        console.print(f"[yellow]{result['character']}[/yellow]: {result['response']}\n")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_chat()
    else:
        test_api()
