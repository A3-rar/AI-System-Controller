import json
import os

#initialize history
history=[]

def log_history(userinput, response):
    try:
        entry= {"role":"user","content":userinput},{"role":"assistant","content":response.message.content}
        with open("history.jsonl", "a") as a:
            a.write(json.dumps(entry) + "\n")
    except Exception as e:
        print(f"--Error logging history: {e}--")


def get_history():
    try:
        if os.path.exists("history.jsonl"):
            with open("history.jsonl", "r") as r:
                for line in r:
                    data = json.loads(line)
                    history.append(data[0])
                    history.append(data[1])
            print("--History loaded successfully--")
        else:
            print("--No prior history found--")
            return
    except Exception as e:
        print(f"--Error getting history: {e}--")


def delete_history():
    try:
        if os.path.exists("history.jsonl"):
            os.remove("history.jsonl")
            if os.path.exists("history.json"):
                print("--history file deletion failed--")
            else:
                print("--history removed successfully--")
        else:
            print("--No history file found--")
    except Exception as e:
        print(f"--Error deleting history: {e}--")
