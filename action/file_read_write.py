import json
import os
import re
from datetime import date
from model import BASE_DIR

#initialize history
history=[]

def log_history(userinput, response):
    try:
        memory_dir = BASE_DIR / "memory"
        memory_dir.mkdir(parents=True, exist_ok=True)
        entry= [{"role":"user","content":userinput},{"role":"assistant","content":response.message.content}]
        with open(memory_dir / f"history_{date.today()}.jsonl", "a") as a:
            a.write(json.dumps(entry) + "\n")
    except Exception as e:
        print(f"--Error logging history: {e}--")


def get_history():
    if input("would you like to insert today's memory(Y/N):").strip().upper() == "N":
        return
    today=date.today()
    try:
        memory_dir = BASE_DIR / "memory"
        memory_dir.mkdir(parents=True, exist_ok=True)
        history_path = memory_dir / f"history_{today}.jsonl"
        if os.path.exists(history_path):
            loaded_history = []
            with open(history_path, "r") as r:
                for line in r:
                    data = json.loads(line)
                    if not isinstance(data, list) or len(data) != 2:
                        raise ValueError("history entry must contain a user and assistant message")
                    loaded_history.extend(data)
            history.extend(loaded_history)
        else:
            print("--Todays history not found--")
            return
    except Exception as e:
        print(f"--Error fetching history: {e}--")


def delete_history():
    today=date.today()
    try:
        history_path = BASE_DIR / "memory" / f"history_{today}.jsonl"
        if os.path.exists(history_path):
            os.remove(history_path)
            if os.path.exists(history_path):
                print("--history file deletion failed--")
        else:
            print("--No history file found--")
    except Exception as e:
        print(f"--Error deleting history: {e}--")


def clear_memory():
    global history
    history=[]

def json_extractor(text):
    match = re.search(r'json\s*(\{.*?\})\s*json', text, re.DOTALL)
    if not match:
        return

    try:
        return json.loads(match.group(1))
    except json.JSONDecodeError:
        return None
