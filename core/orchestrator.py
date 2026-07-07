import requests
import json
from core.ai_engine import generate_red_team_payload, analyze_attack
from core.prompts import RED_TEAM_PROMPT, GENERATOR_PROMPT
from core.mitre_api import fetch_mitre_data
import os

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5-coder:7b")

def extract_json_from_text(text):
    """
    Bulletproof JSON extractor using brace-counting.
    """
    print(f"\n{'='*60}")
    print(f"🔍 ORCHESTRATOR - RAW AI RESPONSE (first 500 chars):")
    print(f"{text[:500]}")
    print(f"{'='*60}\n")
    
    # Clean markdown formatting
    text = text.replace("```json", "").replace("```", "").strip()
    
    # Find the first opening brace
    start = text.find('{')
    if start == -1:
        print(f"❌ No JSON found in response")
        raise Exception("AI did not return JSON format")
    
    # Count braces to find the exact end of the first JSON object
    brace_count = 0
    for i in range(start, len(text)):
        if text[i] == '{':
            brace_count += 1
        elif text[i] == '}':
            brace_count -= 1
            if brace_count == 0:
                json_str = text[start:i+1]
                print(f"✅ Extracted JSON (length: {len(json_str)} chars)")
                try:
                    result = json.loads(json_str)
                    print(f"✅ Successfully parsed JSON!")
                    return result
                except json.JSONDecodeError as e:
                    print(f"❌ JSON parsing failed: {e}")
                    print(f"❌ Problematic JSON (first 300 chars): {json_str[:300]}")
                    raise Exception(f"AI returned malformed JSON: {str(e)}")
    
    print(f"❌ Could not find closing brace for JSON")
    raise Exception("AI returned incomplete JSON")

def run_purple_team_collaboration(scenario_text):
    """
    Orchestrates a full Purple Team exercise:
    1. Red Agent generates an attack payload
    2. Blue Agent analyzes the attack and generates a detection rule
    """
    print("\n" + "="*60)
    print("🟣 PURPLE TEAM COLLABORATION STARTED")
    print("="*60 + "\n")
    
    # STEP 1: Red Team generates attack
    print("🔴 Step 1: Red Agent is generating attack payload...")
    try:
        red_result = generate_red_team_payload(scenario_text)
        print("✅ Red Team completed successfully!")
    except Exception as e:
        print(f"❌ Red Team failed: {e}")
        raise
    
    # STEP 2: Blue Team analyzes the attack
    print("\n🔵 Step 2: Blue Agent is analyzing the attack...")
    
    # Create a highly specific fake log based on the Red Team's attack
    # This prevents the 7B model from hallucinating by giving it exact keywords
    attack_payload = red_result.get("payload", "")
    attack_name = red_result.get("attack_name", "Unknown Attack")
    mitre_id = red_result.get("mitre_id", "Unknown")
    
    # Force the fake log to contain the exact tools mentioned in the payload
    if "mimikatz" in attack_payload.lower() or "sekurlsa" in attack_payload.lower():
        executable = "C:\\Windows\\System32\\mimikatz.exe"
        command_line = f"mimikatz.exe privilege::debug sekurlsa::logonpasswords exit"
    elif "powershell" in attack_payload.lower() or "-enc" in attack_payload.lower():
        executable = "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe"
        command_line = attack_payload
    else:
        executable = "C:\\Windows\\System32\\cmd.exe"
        command_line = attack_payload
    
    fake_attack_log = {
        "EventID": "4688",
        "TimeCreated": "2024-01-15T10:30:00Z",
        "Computer": "WORKSTATION-01",
        "User": "ATTACKER",
        "CommandLine": command_line,
        "ParentProcessName": "C:\\Windows\\System32\\cmd.exe",
        "Image": executable,
        "AttackContext": f"The attacker is performing {attack_name} ({mitre_id}). The malicious executable is {executable}."
    }
    
    try:
        blue_result = analyze_attack(fake_attack_log)
        print("✅ Blue Team completed successfully!")
    except Exception as e:
        print(f"❌ Blue Team failed: {e}")
        raise
    
    # Combine results
    final_result = {
        "scenario": scenario_text,
        "red_team": red_result,
        "blue_team": blue_result
    }
    
    print("\n" + "="*60)
    print("🟣 PURPLE TEAM COLLABORATION COMPLETED")
    print("="*60 + "\n")
    
    return final_result