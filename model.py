import subprocess
import sys
import ollama
import requests
import json
import time
import os
from pathlib import Path
from urllib.parse import urlsplit

#initialize model detail
BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "config.json"
MODELFILE_PATH = BASE_DIR / "config" / "Modelfile"
MODELFILE_ARGUMENT = Path("config") / "Modelfile"


def update_modelfile(newbasemodel):
    global basemodel
    try:
        with open(MODELFILE_PATH, "r", encoding="utf-8") as M:
            data = M.readlines()

        filtered = []
        for line in data:
            if line.strip().lower().startswith("from "):
                continue
            filtered.append(line)

        filtered.append(f"FROM {newbasemodel}\n")
        with open(MODELFILE_PATH, "w", encoding="utf-8") as mf2:
            mf2.writelines(filtered)
        basemodel = newbasemodel
        return True
    except Exception as m:
        print(f"--error updating modelfile:{m}--")
        return False


try:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
        basemodel = config["basemodel"]
        modelname = config["modelname"]
        url = config["url"]

    if not MODELFILE_PATH.is_file():
        raise FileNotFoundError(f"model file not found: {MODELFILE_PATH}")

    # url parsing
    parsed_url = urlsplit(url)
    if not parsed_url.scheme or not parsed_url.netloc:
        raise ValueError("configured URL must include a scheme and host")
    ollama_host = f"{parsed_url.scheme}://{parsed_url.netloc}"
    ollama_env = os.environ.copy()
    ollama_env["OLLAMA_HOST"] = parsed_url.netloc
    health_url = f"{ollama_host}/api/tags"
except Exception as e:
    print(f"--Error loading config file: {e}--")
    sys.exit(1)
else:
    client = ollama.Client(host=ollama_host)
    update_modelfile(basemodel)

def model_create():
    print("--creating model--")
    try:
        server_start()
        ollama_check = subprocess.run(["ollama", "list"], text=True, capture_output=True, env=ollama_env)
        if ollama_check.returncode != 0:
            detail = ollama_check.stderr.strip() or ollama_check.stdout.strip()
            print(f"--Ollama list failed (exit code {ollama_check.returncode}): {detail}--")
            return False

        create_result = subprocess.run(["ollama", "create", modelname, "-f", str(MODELFILE_ARGUMENT)],text=True,capture_output=True,env=ollama_env,cwd=BASE_DIR,)
        if create_result.returncode == 0:
            return True

        detail = create_result.stderr.strip() or create_result.stdout.strip()
        print(f"--model creation failed (exit code {create_result.returncode}): {detail}--")
        return False
    except FileNotFoundError:
        print("--Ollama not found--")
        return False

def server_start():
    try:
        try:
            if requests.get(health_url, timeout=2).status_code == 200:
                return
        except requests.RequestException:
            pass

        subprocess.Popen(["ollama", "serve"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=ollama_env,)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            try:
                if requests.get(health_url, timeout=2).status_code == 200:
                    return
            except requests.RequestException:
                pass
            time.sleep(1)
        print("--server did not become ready within 30 seconds--")
        server_stop(1)
    except FileNotFoundError as o:
        print(f"--Ollama not found--")
        sys.exit(1)
    except Exception as e:
        print(f"--Error occured while starting server {e}--")
        sys.exit(1)

def server_stop(code=0):
    try:
        subprocess.run(["ollama", "stop", modelname],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=ollama_env,)
        #subprocess.run(["taskkill","/f","/t","/im","ollama.exe"],stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("--Agent stopped successfully--")
        sys.exit(code)
    except Exception as s:
        print(f"--Error stopping agent, potential memory and process leaks: {s}--")
        sys.exit(1)

def model_delete():
    print("--deleting model--")
    try:
        delete_result = subprocess.run(["ollama", "rm", modelname],text=True,capture_output=True,env=ollama_env,)
        if delete_result.returncode == 0:
            server_stop(0)

        detail = delete_result.stderr.strip() or delete_result.stdout.strip()
        print(f"--model deletion failed (exit code {delete_result.returncode}): {detail}--")
        server_stop(1)
    except FileNotFoundError:
        print("--Ollama not found--")
        server_stop(1)
    except Exception as e:
        print(f"--error occured while deleting model: {e} --")
        server_stop(1)
        

def model_check():
    for attempt in range(3,0,-1):
        newbasemodel = input(f"ENTER CORRECT NAME FOR NEW BASE MODEL (attempt remaining{attempt}): ").lower()
        if newbasemodel == "stop":
            return
        try:
            client.show(newbasemodel)
            model_change(newbasemodel)
            return
        except ollama.ResponseError as oe:
            print(f"--{oe}--")
            continue
        except ConnectionError as ce:
            print(f"--error connecting to model: {ce}--")
            server_start()
            continue
    print("--failed to change base model after 3 attempts--")


def model_change(newbasemodel):
    print("--changing base model--")
    global basemodel
    previous_basemodel = basemodel
    previous_modelfile = None
    try:
        with open(MODELFILE_PATH, "r", encoding="utf-8") as modelfile:
            previous_modelfile = modelfile.read()

        if not update_modelfile(newbasemodel):
            with open(MODELFILE_PATH, "w", encoding="utf-8") as modelfile:
                modelfile.write(previous_modelfile)
            basemodel = previous_basemodel
            return
        if not model_create():
            with open(MODELFILE_PATH, "w", encoding="utf-8") as modelfile:
                modelfile.write(previous_modelfile)
            basemodel = previous_basemodel
            return

        if not update_config():
            with open(MODELFILE_PATH, "w", encoding="utf-8") as modelfile:
                modelfile.write(previous_modelfile)
            basemodel = previous_basemodel
            if not model_create():
                print("--failed to restore the previous model after config update failed--")
    except SystemExit:
        if previous_modelfile is not None:
            try:
                with open(MODELFILE_PATH, "w", encoding="utf-8") as modelfile:
                    modelfile.write(previous_modelfile)
                basemodel = previous_basemodel
            except OSError as restore_error:
                print(f"--error restoring previous base model configuration: {restore_error}--")
        raise
    except Exception as m:
        if previous_modelfile is not None:
            try:
                with open(MODELFILE_PATH, "w", encoding="utf-8") as modelfile:
                    modelfile.write(previous_modelfile)
                basemodel = previous_basemodel
            except OSError as restore_error:
                print(f"--error restoring previous base model configuration: {restore_error}--")
        print(f"--error changing base model:{m}--")


def model_rename():
    global modelname
    previous_modelname = modelname
    config_updated = False
    try:
        new_modelname = input("ENTER NEW NAME FOR MODEL: ").strip()
        if not new_modelname:
            print("--model name cannot be empty--")
            return
        if (new_modelname == previous_modelname+":latest" or new_modelname == previous_modelname):
            print("--new model name matches the current name--")
            return

        ollama_check = subprocess.run(["ollama", "list"], text=True, capture_output=True, env=ollama_env)
        if ollama_check.returncode != 0:
            detail = ollama_check.stderr.strip() or ollama_check.stdout.strip()
            print(f"--Ollama list failed (exit code {ollama_check.returncode}): {detail}--")
            return
        existing_names = {
            line.split()[0]
            for line in ollama_check.stdout.splitlines()[1:]
            if line.split()
        }
        if new_modelname in existing_names:
            print("--model with the new name already exists--")
            return

        modelname = new_modelname
        if not model_create():
            modelname = previous_modelname
            return
        if not update_config():
            modelname = previous_modelname
            delete_result = subprocess.run(["ollama", "rm", new_modelname],text=True,capture_output=True,env=ollama_env,)
            if delete_result.returncode != 0:
                detail = delete_result.stderr.strip() or delete_result.stdout.strip()
                print(f"--config update failed and new model cleanup failed: {detail}--")
            return

        config_updated = True
        delete_result = subprocess.run(["ollama", "rm", previous_modelname],text=True,capture_output=True,env=ollama_env,)
        if delete_result.returncode != 0:
            detail = delete_result.stderr.strip() or delete_result.stdout.strip()
            print(f"--model was renamed, but the previous model could not be removed: {detail}--")
    except Exception as a:
        if not config_updated:
            modelname = previous_modelname
        print(f"--error while renaming model: {a}--")


def update_config():
    config_path = BASE_DIR / "config" / "config.json"
    temp_path = config_path.with_suffix(".json.tmp")
    try:
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump({
                        "basemodel": basemodel,
                        "modelname": modelname,
                        "url": url
                        }, f, indent=2)
        temp_path.replace(config_path)
        return True
    except Exception as e:
        print(f"--Error updating config file: {e}--")
        try:
            temp_path.unlink(missing_ok=True)
        except OSError as cleanup_error:
            print(f"--Error removing temporary config file: {cleanup_error}--")
        return False