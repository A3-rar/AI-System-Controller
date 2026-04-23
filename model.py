import subprocess
import sys
import ollama
import requests
import json

#initialize model detail
client=ollama.Client()
try:
    with open('config.json','r') as f:
        config = json.load(f)
        model=config["model"]
        url=config["url"]
        modelfile_path=config["modelfile_path"]
except Exception as e:
    print(f"--Error loading config file: {e}--")
    sys.exit()

def create_model():
    print("--creating model--")
    try:
        subprocess.run(["ollama", "rm", model], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if subprocess.run(["ollama", "create", model, "-f", modelfile_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode==0:
            print("--model created successfully--")
            return
    except ollama.ResponseError as o:
            print(f"--Error creating model {o}--")
            return


def model_start():
    print("--starting server--")
    try:
        subprocess.Popen(["ollama","serve"],stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for i in range(3):
            #print(f"--trial:{i+1}--")
            if requests.get(url,timeout=5).status_code == 405:
                print("--server started successfully--")
                return
    except ollama.ResponseError as o:
        print(f"--Error starting server {o}--")


def model_stop():
    print("--shutting magpie--")
    try:
        if subprocess.run(["taskkill","/f","/im","ollama.exe"],stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0:
            print("--magpie stopped successfully--")
            sys.exit()
    except Exception as e:
        print(f"--Error stopping magpie, potential memory and process leaks: {e}--")


def model_delete():
    print("--deleting model--")
    try:
        if subprocess.run(["ollama","rm",model],stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0:
            print("--model deleted successfully--")
            model_stop()
            return
        else:
            print("--model deletion failed--")
            model_stop()
            return
    except ollama.ResponseError as o:
        print(f"--Error deleting model {o}--")
        model_stop()
        return
