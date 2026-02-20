import model

model.model_start()
model.get_history()

while True:
    userinput = input("you: ").strip()
    if ''.join(userinput.split()).lower() in ('exit', 'quit'):
        break
    response= model.client.chat(model=model.model,messages=[*model.history,{"role":"user","content":userinput}])
    print("magpie: ",response.message.content)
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