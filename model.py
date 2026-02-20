import json
import subprocess
import ollama
import os

#initialize model
client=ollama.Client()
url="http://localhost:11434/api/chat"
model='blue-magpie'

#initialize history
history=[]


def model_start():
    print("/starting magpie/")
    subprocess.Popen("ollama serve",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    print("/magpie started successfully/")

def model_stop():
    print("/stopping magpie/")
    subprocess.call("taskkill /f /im ollama.exe",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    print("/magpie stopped successfully/")

def log_history(userinput, response):
    try:
        entry= {"role":"user","content":userinput},{"role":"assistant","content":response.message.content}
        with open("history.jsonl", "a") as a:
            a.write(json.dumps(entry) + "\n")
    except Exception as e:
        print(f"Error logging history: {e}")


def get_history():
    if os.path.exists("history.jsonl"):
        with open("history.jsonl", "r") as r:
            for line in r:
                data = json.loads(line)
                history.append(data[0])
                history.append(data[1])
    else:
        return
