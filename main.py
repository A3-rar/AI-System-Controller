import model

model.model_start()

history=[]

while True:
    userinput=input("you: ").strip()
    if userinput.lower() in ('exit','quit'):
        print("bye")
        break
    response= model.client.generate(model=model.model,prompt=userinput)
    print("magpie: ",response.response)
    history.append(response.response)
