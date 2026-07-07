import json
from core.ai_engine import analyze_attack

# 1. Load the raw attack log
with open('logs/sample_attack.json', 'r') as f:
    raw_log = json.load(f)

# 2. Pass it to our AI Engine
print("🚀 Starting Modular AI Pipeline...")
result = analyze_attack(raw_log)

# 3. Print the beautiful final result
print("\n✅ SUCCESS! Here is the AI Analysis:")
print(json.dumps(result, indent=2))