import subprocess
import sys
import ollama
import requests
import json

#initialize model detail
client=ollama.Client()


try:
    print("--loading config file--")
    with open('config.json','r') as f:
        config = json.load(f)
        basemodel = config["basemodel"]
        model=config["model"]
        url=config["url"]
        modelfile_path=config["modelfile_path"]
except Exception as e:
    print(f"--Error loading config file: {e}--")
    sys.exit()

def model_create():
    print("--creating model--")
    try:
        subprocess.run(["ollama", "rm", model], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        modcretrc=subprocess.run(["ollama", "create", model, "-f", modelfile_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode
        if modcretrc==0:
            print("--model created successfully--")
            return
        elif modcretrc==1:
            print(f"--model creation failed, modelfile not found--")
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
    except Exception as s:
        print(f"--Error stopping magpie, potential memory and process leaks: {s}--")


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


def model_change(nbmodel):
    print("--changing base model--")
    global basemodel
    try:
        with open("C:/Users/abrar/OneDrive/Documents/CODING/language experiments/PYTHON/computer Ai/Modelfile","r") as M:
            data = M.readlines()
        data = data[:-1]
        data += f"FROM {nbmodel}"
        with open("C:/Users/abrar/OneDrive/Documents/CODING/language experiments/PYTHON/computer Ai/Modelfile","w") as mf2:
            mf2.writelines(data)
        basemodel=nbmodel
        model_create()
    except Exception as m:
        print(f"--there was an error changing base model:{m}--")


def model_check():
    newbasemodel = input("ENTER CORRECT NAME FOR NEW BASE MODEL: ").lower()
    print("--checking model--")
    try:
        ollama.show(newbasemodel)
        print("--model found on machine--")
        model_change(newbasemodel)
    except Exception as a:
        print(f"--{a}--")


def model_rename():
    print("--rename model--")
    global model
    try:
        model=input("ENTER NEW NAME FOR MODEL: ")
        model_create()
    except Exception as a:
        print(f"--error while renaming model: {a}--")