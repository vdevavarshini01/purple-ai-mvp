import requests
import json

# This is the address where Ollama is running on your computer
OLLAMA_URL = "http://localhost:11434/api/generate"

# The question we will ask the AI
question = "Hello! Please introduce yourself in one sentence."

# Prepare the data to send to Ollama
data = {
    "model": "qwen2.5-coder:7b",
    "prompt": question,
    "stream": False  # This means "give me the full answer at once"
}

# Send the request to Ollama
print("🤖 Asking the AI...")
response = requests.post(OLLAMA_URL, json=data)

# NEW DEBUG LINE:
print("RAW AI OUTPUT:", response.text)

ai_answer = response.json()["response"]

print("\n✅ AI Response:")
print(ai_answer)