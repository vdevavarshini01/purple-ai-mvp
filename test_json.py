import requests
import json

# 1. Read the attack log we just created
with open('logs/sample_attack.json', 'r') as file:
    attack_log = json.load(file)

# 2. Create a prompt that FORCES JSON output
prompt = f"""
Analyze this attack log: {attack_log}

Output ONLY a valid JSON object with these exact keys:
- "technique_id": (The MITRE ATT&CK ID, e.g., T1059.001)
- "tactic": (The tactic name, e.g., Execution)
- "summary": (A one-sentence summary of the attack)

Do not write any text outside the JSON object.
"""

# 3. Send to Ollama
data = {
    "model": "qwen2.5-coder:7b",
    "prompt": prompt,
    "stream": False,
    "format": "json" # <--- THIS IS THE MAGIC PART! It forces JSON
}

OLLAMA_URL = "http://localhost:11434/api/generate"

print("🤖 Analyzing attack log...")
response = requests.post(OLLAMA_URL, json=data)

# Get the raw text response
raw_response = response.json()["response"]

# 4. Parse the text into a real Python dictionary
parsed_json = json.loads(raw_response)

# Print it beautifully
print("\n✅ AI JSON Output:")
print(json.dumps(parsed_json, indent=2))
