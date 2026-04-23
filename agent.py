import sys
import action.file_read_write as FileReadWrite
import model

#initialize server
model.model_start()

#initialize action
pause_history = False
FileReadWrite.get_history()

#initialize model
try:
    model.client.chat(model=model.model, messages=[{"role": "system","content": "!!THIS IS A SYSTEM GENERATED MESSAGE TO INITIALIZE THE MODEL, THIS MESSAGE IS DISPLAYED AT THE START OF EACH SESSION, REFRAIN FROM REPLYING TO THIS!!"}])
except model.ollama.ResponseError as e:
    if e.status_code == 400 or e.status_code == 404:
        model.model_create()
    else:
        model.model_stop()
        sys.exit()

print("-- type '\\help' to display the list of available system commands--")


try:
    # agent loop
    while True:
        print(model.basemodel)
        userinput = input("-you: ").strip()
        #system behaviour
        if ''.join(userinput.split()).lower() in '\\help':
            print("--help: available system commands: \n--1.close-assistant:\t'exit', 'quit','bye','close'\n--2.deleting-model:\t'delete model'\n--3.history-control:\t'pausehistory', 'resumehistory'/'continuehistory'\n--4.delete-history:\t'delete history'\n--5.rebuild-model:\t'rebuild model'\n--6.change-base-model:\t'change base model'\n--7.rename-model\t'rename model'")
            continue
        if ''.join(userinput.split()).lower() in ('exit', 'quit','bye','close'):
            break
        if ''.join(userinput.split()).lower() in 'deletemodel':
            model.model_delete()
            sys.exit()
        if ''.join(userinput.split()).lower() in 'deletehistory':
            FileReadWrite.delete_history()
            continue
        if ''.join(userinput.split()).lower() in 'pausehistory':
            print("--history has been paused--")
            pause_history=True
            continue
        if ''.join(userinput.split()).lower() in ('resumehistory','continuehistory'):
            print("--history is being recorded--")
            pause_history=False
            continue
        if ''.join(userinput.split()).lower() in 'rebuildmodel':
            model.model_create()
            continue
        if ''.join(userinput.split()).lower() in 'changebasemodel':
            model.model_check()
            continue
        if ''.join(userinput.split()).lower() in 'renamemodel':
            model.model_rename()
            continue

        response= model.client.chat(model=model.model,messages=[*FileReadWrite.history,{"role":"user","content":userinput}])
        print("-magpie: ",response.message.content)

        #history recording
        if not pause_history:
            FileReadWrite.history += [{"role": "user", "content": userinput},{"role": "assistant", "content": response.message.content}]
            FileReadWrite.log_history(userinput, response)
    # agent loop end
except Exception as e:
    print(f"--error occurred:{e}--")
    model.model_stop()
    sys.exit()


#agent exit
model.model_stop()



# def extract_and_execute(json_string):
#     command = json.loads(json_string)['action']
#     print(f"Executing: {command}")
#
#     # Replace 'magpie.ai exec' with your actual command runner
#     command_runner = "magpie.ai exec"
#
#     try:
#         import subprocess
#         output = subprocess.check_output(command_runner + " " + command, shell=True)
#         print(output.decode('utf-8'))
#     except subprocess.CalledProcessError as e:
#         print(f"Command failed with error code {e.returncode}")
#         print(e.output.decode('utf-8'))