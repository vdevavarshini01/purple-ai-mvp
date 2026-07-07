import requests
import json

# 1. Read all our data files
with open('logs/sample_attack.json', 'r') as f:
    attack_log = json.load(f)

with open('data/mitre_context.json', 'r') as f:
    mitre_data = json.load(f)

with open('data/example_sigma.yaml', 'r') as f:
    sigma_example = f.read() # Read as plain text

# 2. Build the "Mega Prompt"
prompt = f"""
You are an expert Purple Team AI. 
Analyze the following Red Team Attack Log and generate a detection rule.

[ATTACK LOG]
{attack_log}

[MITRE ATT&CK REFERENCE]
{mitre_data}

[EXAMPLE SIGMA RULE FORMAT]
{sigma_example}

OUTPUT STRICTLY IN JSON FORMAT WITH THESE EXACT KEYS:
- "evidence": (List of 3 specific suspicious things found in the log)
- "mitre_id": (The exact MITRE ID from the reference that matches)
- "mitre_tactic": (The tactic name)
- "sigma_rule": (A new Sigma rule in YAML format based on the example, tailored to catch THIS specific attack)
- "detection_gap": (Why a standard rule might miss this)

Do not output any text outside the JSON object.
"""

# 3. Send to Ollama
data = {
    "model": "qwen2.5-coder:7b",
    "prompt": prompt,
    "stream": False,
    "format": "json" # Forces JSON output
}

OLLAMA_URL = "http://localhost:11434/api/generate"

print("🤖 Analyzing attack with full context...")
response = requests.post(OLLAMA_URL, json=data)

# Get the raw text response
print("RAW OUTPUT:", response.text)
raw_response = response.json()["response"]

# 4. Parse and print beautifully
parsed_json = json.loads(raw_response)

print("\n✅ FINAL AI ANALYSIS:")
print(json.dumps(parsed_json, indent=2))