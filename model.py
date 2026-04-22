import json
import subprocess
import ollama
import os
import requests

#initialize model
client=ollama.Client()
url="http://localhost:11434/api/chat"
model="blue-magpie"
modelfile_path="C:/Users/abrar/OneDrive/Documents/CODING/language experiments/PYTHON/computer Ai/Modelfile"

#initialize history
history=[]

def create_model():
    print("--creating model--")
    try:
        subprocess.run(["ollama", "create", model, "-f", modelfile_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("--model created successfully--")
        return True
    except ollama.ResponseError as o:
        if o.status_code == 404:
            print(f"--Error creating model {o}--")
            return False


def model_start():
    print("--starting server--")
    try:
        subprocess.Popen(["ollama","serve"],stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for i in range(3):
            if requests.get(url,timeout=5).status_code == 405:
                print("--server started successfully--")
                return
    except ollama.ResponseError as o:
        print(f"--Error starting server {o}--")

def model_stop():
    print("--stopping magpie--")
    try:
        subprocess.run(["taskkill","/f","/im","ollama.exe"],stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("--magpie stopped successfully--")
    except Exception as e:
        print(f"--Error stopping magpie, potential memory and process leaks: {e}--")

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

