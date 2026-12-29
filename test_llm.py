# Import the Ollama client
from ollama import Client

# Connect to the local Ollama server
client = Client(host='http://127.0.0.1:11434')

# Send a test request to the language model
response = client.chat(
    model='qwen3.5:9b',
    messages=[
        {'role': 'user', 'content': 'Explain what RAG is in two sentences.'}
    ],
    think=False,
    stream=False
)

# Print the generated answer
print(response.message.content)