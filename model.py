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
        basemodel = config["basemodel"]
        modelname=config["modelname"]
        url=config["url"]
        modelfile_path=config["modelfile_path"]
except Exception as e:
    print(f"--Error loading config file: {e}--")
    sys.exit(0)

def model_create():
    print("--creating model--")
    try:
        subprocess.run(["ollama", "rm", modelname], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        modelcreatreturn=subprocess.run(["ollama", "create", modelname, "-f", modelfile_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode
        if modelcreatreturn==0:
            #client.chat(model=model.model, messages=[*FileReadWrite.history, {"role": "system", "content": "--model created successfully--"}])
            return
        elif modelcreatreturn==1:
            print(f"--model creation failed, modelfile not found--")
            #client.chat(model=modelname, messages=[*FileReadWrite.history,{"role": "system", "content": "--model creation failed, modelfile not found--"}])
    except ollama.ResponseError as o:
            print(f"--Error creating model {o}--")
            #client.chat(model=modelname, messages=[*FileReadWrite.history, {"role": "system", "content": f"--error creating model {o}--"}])
            return


def server_start():
    try:
        subprocess.Popen(["ollama","serve"],stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for i in range(3):
            #print(f"--trial:{i+1}--")
            if requests.get(url,timeout=5).status_code == 405:
                return
            else:
                print("--server timeout--")
                server_stop()
    except Exception as o:
        print(f"--Error starting server {o}--")
        sys.exit()


def server_stop():
    try:
        subprocess.run(["taskkill","/f","/t","/im","ollama.exe"],stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"--{modelname} stopped successfully--")
        sys.exit(0)
    except Exception as s:
        print(f"--Error stopping {modelname}, potential memory and process leaks: {s}--")
        sys.exit(0)

def model_delete():
    print("--deleting model--")
    try:
        if subprocess.run(["ollama","rm",modelname],stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0:
            server_stop()
            return
        else:
            print("--model deletion failed--")
            server_stop()
            return
    except ollama.ResponseError as o:
        print(f"--Error deleting model {o}--")
        server_stop()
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
        if subprocess.run(["ollama","rm",modelname],stdout=subprocess.PIPE, stderr=subprocess.PIPE).returncode == 0:
            model_create()
    except Exception as m:
        print(f"--there was an error changing base model:{m}--")
        #client.chat(model=modelname, messages=[*FileReadWrite.history, {"role": "system", "content": f"--error changing base model {m}--"}])

def model_check():
    newbasemodel = input("ENTER CORRECT NAME FOR NEW BASE MODEL: ").lower()
    try:
        ollama.show(newbasemodel)
        model_change(newbasemodel)
    except Exception as a:
        print(f"--error checking model{a}--")
        #client.chat(model=modelname, messages=[*FileReadWrite.history, {"role": "system", "content": f"--error checking model {a}--"}])


def model_rename():
    print("--rename model--")
    global modelname
    try:
        modelname=input("ENTER NEW NAME FOR MODEL: ")
        model_create()
    except Exception as a:
        print(f"--error while renaming model: {a}--")
        #client.chat(model=modelname, messages=[*FileReadWrite.history, {"role": "system", "content": f"--error renaming model {a}--"}])