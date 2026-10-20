import subprocess
import sys
import action.file_read_write as FileReadWrite
import model

pause_history = False

def main():
    while True:
        try:
            choice = int(input("--run an existing model(1) or create new from config(2): "))
        except ValueError:
            print("--invalid value try again--")
            continue
        if choice == 1:
            break
        elif choice == 2:
            if not model.model_create():
                sys.exit(1)
            break
        else:
            print("--invalid value try again--")
        
    try:
        # initialize server
        print("--initializing agent--")
        model.server_start()
        FileReadWrite.get_history()

        # initialize model
        try:
            model.client.chat(model=model.modelname, messages=[{"role": "system","content": "!!THIS IS A SYSTEM GENERATED MESSAGE TO LOAD THE MODEL!!"}])
        except model.ollama.ResponseError as e:
            try:
                if e.status_code == 400 or e.status_code == 404:
                    if not model.model_create():
                        model.server_stop(1)
                    model.client.chat(model=model.modelname, messages=[{"role": "system","content": "!!THIS IS A SYSTEM GENERATED MESSAGE TO LOAD THE MODEL!!"}])
                else:
                    model.server_stop(1)
                    sys.exit(1)
            except model.ollama.ResponseError as e:
                print(f"--{e.error}--")
                model.server_stop(1)
                sys.exit(1)
            except Exception as e:
                print(f"--error initializing model: {e}--")
                model.server_stop(1)
                sys.exit(1)

        try:
            # agent loop
            while True:
                userinput = input("--you: ").strip()
                if not userinput:
                    continue
                
                # first response
                current_messages = [*FileReadWrite.history, {"role": "user", "content": userinput}]
                response = model.client.chat(model=model.modelname, messages=current_messages)
                print("-AI: ",response.message.content,flush=True)


                # json payload
                json_payload = FileReadWrite.json_extractor(response.message.content)

                # execution of payload
                try:
                    if isinstance(json_payload, dict):
                        if json_payload.get("type") == "system":
                            sysexecute(json_payload["payload"])

                        elif json_payload.get("type") == "shell":
                            output = termexecute(json_payload["payload"])
                            
                            # second response
                            followup_messages = current_messages + [
                                {"role": "assistant", "content": response.message.content},
                                {"role": "system", "content": "Command output: "+ output}
                            ]
                            response = model.client.chat(model=model.modelname, messages=followup_messages)
                            print("--AI: ",response.message.content,flush=True)
                except KeyError:
                    print("--invalid json, no payload--")


                if not pause_history:
                    FileReadWrite.history += [
                        {"role": "user", "content": userinput},
                        {"role": "assistant", "content": response.message.content}
                    ]
                    FileReadWrite.log_history(userinput, response)
    
        except Exception as n:
            print(f"--application error occurred:{n}--")
            
        # agent exit
        model.server_stop(1)
        sys.exit(1)
    except KeyboardInterrupt:
        print("--keyboard interrupt detected--")
        model.server_stop(2)
        sys.exit(2)
    except Exception as e:
        print(f"--application error occurred:{e}--")
        model.server_stop(1)
        sys.exit(1)

def sysexecute(payload):
    try:
        global pause_history
        match payload:
            case '0':
                model.server_stop()
                sys.exit(0)
            case '1':
                model.model_delete()
                sys.exit(0)
            case '2':
                print("--history has been paused--")
                pause_history = True
            case '3':
                print("--history is being recorded--")
                pause_history = False
            case '4':
                FileReadWrite.delete_history()
            case '5':
                model.model_create()
            case '6':
                model.model_check()
            case '7':
                model.model_rename()
            case '8':
                FileReadWrite.clear_memory()
    except Exception as e:
        print(f"--error executing system command: {e}--")

def termexecute(payload):
    try:
        confirmation = input(f"--would you like to proceed with this command(Y/N): {payload} : ").strip().upper()
        if confirmation != "Y":
            return "--command not executed--"
            
        output = subprocess.run(
            ["powershell", "-NoProfile", "-Command", payload],
            text=True,
            capture_output=True,
        )
        
        result = []
        if output.stdout:
            result.append(f"stdout:\n{output.stdout.rstrip()}")
        if output.stderr:
            result.append(f"stderr:\n{output.stderr.rstrip()}")
        result.append(f"return code: {output.returncode}")
        return "\n".join(result)
    except Exception as e:
        print(f"--error executing terminal command: {e}--")
        return f"error executing terminal command: {e}"

if __name__ == "__main__":
    main()