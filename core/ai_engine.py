import requests
import json
import os
from core.preprocessor import clean_attack_log
from core.prompts import GENERATOR_PROMPT, VALIDATOR_PROMPT, RED_TEAM_PROMPT, SEMANTIC_VALIDATOR_PROMPT, FAKE_LOG_PROMPT
from core.vector_db import search_sigma_rules
from core.mitre_api import fetch_mitre_data

# Settings for our local AI
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5-coder:7b")


# STRICT AI SETTINGS (Low temperature = less hallucination, more logic)
AI_OPTIONS = {
    "temperature": 0.1,  # Very low creativity
    "top_p": 0.9,
    "num_predict": 1024
}

def extract_json_from_text(text):
    """Bulletproof JSON extractor."""
    text = text.replace("```json", "").replace("```", "").strip()
    start = text.find('{')
    if start == -1:
        raise Exception("AI did not return JSON format")
    
    brace_count = 0
    for i in range(start, len(text)):
        if text[i] == '{': brace_count += 1
        elif text[i] == '}':
            brace_count -= 1
            if brace_count == 0:
                return json.loads(text[start:i+1])
    raise Exception("AI returned incomplete JSON")

def validate_sigma_rule(sigma_rule, attack_description, mitre_id):
    final_prompt = SEMANTIC_VALIDATOR_PROMPT.format(
        sigma_rule=sigma_rule, attack_description=attack_description, mitre_id=mitre_id
    )
    payload = {
        "model": MODEL_NAME, "prompt": final_prompt, "stream": False, "options": AI_OPTIONS
    }
    print("🔍 AI Semantic Validator is checking logic...")
    response = requests.post(OLLAMA_URL, json=payload)
    validated_text = response.json().get("response", sigma_rule)
    return validated_text.replace("```yaml", "").replace("```", "").strip()

def analyze_attack(raw_log):
    cleaned_log = clean_attack_log(raw_log)
    print("📚 Vector Database bypassed for stricter AI control")
    sigma_examples = "No examples provided. Generate based on the log only."
    print("🌐 Fetching live MITRE data...")
    mitre_data = fetch_mitre_data()
    
    final_prompt = GENERATOR_PROMPT.format(attack_log=cleaned_log, mitre_data=mitre_data, sigma_example=sigma_examples)
    
    payload = {
        "model": MODEL_NAME, "prompt": final_prompt, "stream": False, "format": "json", "options": AI_OPTIONS
    }
    
    print(" Blue Team AI is analyzing...")
    response = requests.post(OLLAMA_URL, json=payload)
    parsed_json = extract_json_from_text(response.json()["response"])
    
    parsed_json["sigma_rule"] = validate_sigma_rule(
        parsed_json.get("sigma_rule", ""), str(cleaned_log), parsed_json.get("mitre_id", "Unknown")
    )
    return parsed_json

def generate_red_team_payload(scenario_text):
    print("🌐 Fetching live MITRE data...")
    mitre_data = fetch_mitre_data()
    
    final_prompt = RED_TEAM_PROMPT.format(scenario=scenario_text, mitre_data=mitre_data)
    
    payload = {
        "model": MODEL_NAME, "prompt": final_prompt, "stream": False, "format": "json", "options": AI_OPTIONS
    }
    
    print("🔴 Red Team AI is generating payload...")
    response = requests.post(OLLAMA_URL, json=payload)
    return extract_json_from_text(response.json()["response"])

def generate_fake_log(scenario_text):
    final_prompt = FAKE_LOG_PROMPT.format(scenario=scenario_text)
    payload = {
        "model": MODEL_NAME, "prompt": final_prompt, "stream": False, "format": "json", "options": AI_OPTIONS
    }
    print("🎭 Generating fake log...")
    response = requests.post(OLLAMA_URL, json=payload)
    return extract_json_from_text(response.json()["response"])