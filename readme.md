# Requirements:
    python 3.10+
    python libraries:
        ollama
        json
        sys
        subprocess
        requests
        os
        re
        datetime
        time
        pathlib
        urllib
        
    other requirements:
        capable system for ai models
        ollama application installed
        ollama model locally installed
        config and modelfile updated accordingly-parameters can be flexible

# IMPORTANT:
    -DONT change file paths
    -If the AI model is not working properly and is providing inconsistent responses then its a system limitation not an application issue, upgrade your system.
    -history is read as per the current date

# NOTE.
    -Files apart from "config.json" and "Modelfile" and "History" need not be touched until and unless you are familiar with development in python and ollama.
    -Make careful changes in Config and Modelfile otherwise they can cause the model to not be loaded properly.
    -The application will pull a model from repository mentioned in the modelfile and config incase they are not available locally.
    -Memories are stored permanently in the history file. you can export and import accordingly
    -if the ai does not return a json payload ask it to use a payload for that command
    

# Run the main.py only

this was tested using qwen3:8b
on windows 11