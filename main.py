import ollama

client= ollama.Client()
model="llama3.2:1b"

response=client.generate(model=model, prompt="What is the capital of France?")
print(response.response)