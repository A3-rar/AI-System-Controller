import ollama

client=ollama.Client()
url="http://localhost:11434/api/chat"
history=[]
model='blue-magpie'

while True:
    userinput=input("you: ").strip()
    payload={"model":model,"messages":[{"role":"user","content":userinput}]}
    if userinput.lower() in ('exit','quit'):
        print("bye")
        break
    response= client.generate(model=model,prompt=userinput)
    print("magpie: ",response.response)
    history.append(response.response)
