import subprocess
import ollama
def model_start():
    print("starting magpie")
    subprocess.call("ollama list &exit",stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    print("magpie started successfully")
client=ollama.Client()
url="http://localhost:11434/api/chat"
model='blue-magpie'