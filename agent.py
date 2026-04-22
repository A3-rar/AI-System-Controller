import sys
import model

model.model_start()
model.get_history()

try:
    model.client.chat(model=model.model, messages=[{"role": "system","content": "!!THIS IS A SYSTEM GENERATED MESSAGE TO INITIALIZE THE MODEL, THIS MESSAGE IS DISPLAYED AT THE START OF EACH SESSION, REFRAIN FROM REPLYING TO THIS!!"}])
except model.ollama.ResponseError as e:
    print(f"--{e}--")
    if not model.create_model():
        model.model_stop()
        sys.exit()

while True:
    userinput = input("-you: ").strip()
    if ''.join(userinput.split()).lower() in ('exit', 'quit','bye','close'):
        break

    response= model.client.chat(model=model.model,messages=[*model.history,{"role":"user","content":userinput}])
    print("-magpie: ",response.message.content)
    model.history+= [{"role":"user","content":userinput},{"role":"assistant","content":response.message.content}]
    model.log_history(userinput, response)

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