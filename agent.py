import subprocess
import sys
import action.file_read_write as FileReadWrite
import model
import json

pause_history=False

def main():
    try:
        # initialize server
        print("--initializing agent--")
        model.server_start()
        FileReadWrite.get_history()


        # initialize model
        try:
            model.client.chat(model=model.modelname, messages=[{"role": "system","content": "!!THIS IS A SYSTEM GENERATED MESSAGE TO INITIALIZE THE MODEL!!"}])
        except model.ollama.ResponseError as e:
            if e.status_code == 400 or e.status_code == 404:
                model.model_create()
            else:
                model.server_stop()
                sys.exit()

        try:
            # agent loop
            while True:
                userinput = input("-you: ").strip()
                response = model.client.chat(model=model.modelname,messages=[*FileReadWrite.history, {"role": "user", "content": userinput}])
                json_payload = json_extractor(response.message.content)
                print("-magpie: ", response.message.content)

                #system behaviour
                if json_payload:
                    if json_payload["type"] == "system":
                        sysexecute(json_payload["payload"])
                    elif json_payload["type"] == "shell":
                        termexecute(json_payload["payload"])

                #history recording
                if not pause_history:
                    FileReadWrite.history += [{"role": "user", "content": userinput},{"role": "assistant", "content": response.message.content}]
                    FileReadWrite.log_history(userinput, response)

            # agent loop end
        except Exception as n:
            print(f"--application error occurred:{n}--")

        # agent exit
        model.server_stop()
        sys.exit(0)
    except KeyboardInterrupt:
        model.server_stop()
        sys.exit(0)



def json_extractor(resp):
    try:
        json_part = resp.split("[JSON")[1].split("JSON]")[0]
        return json.loads(json_part)
    except (Exception, IndexError, json.JSONDecodeError):
        return False

def sysexecute(payload):
    try:
        global pause_history
        print(f"this is sysexecute:{payload}")
        match payload:
            # print("--help: available system commands: \n--1.close-assistant:\t'exit', 'quit','bye','close'\n--2.deleting-model:\t'delete model'\n--3.history-control:\t'pausehistory', 'resumehistory'\n--4.delete-history:\t'delete history'\n--5.rebuild-model:\t'rebuild model'\n--6.change-base-model:\t'change base model'\n--7.rename-model\t'rename model'\n--8.clear-current-history\t'clear history'")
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
                FileReadWrite.clear_history()
    except Exception as e:
        print(f"--error executing system command: {e}--")

def termexecute(payload):
    try:
        print(subprocess.run([payload],shell=True).stdout)
    except Exception as e:
        print(f"--error executing terminal command: {e}--")

if __name__ == "__main__":
    main()