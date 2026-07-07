from attackcti import attack_client
import json
import os
from datetime import datetime, timedelta

# File to cache the MITRE data locally
CACHE_FILE = "data/mitre_live_cache.json"
CACHE_DURATION_HOURS = 24  # Refresh cache every 24 hours

def fetch_mitre_data(force_refresh=False):
    """
    Fetches live MITRE ATT&CK data from the official servers.
    Caches it locally for 24 hours to avoid hitting the API every time.
    """
    # Check if we have a recent cache
    if not force_refresh and os.path.exists(CACHE_FILE):
        file_age = datetime.now() - datetime.fromtimestamp(os.path.getmtime(CACHE_FILE))
        if file_age < timedelta(hours=CACHE_DURATION_HOURS):
            print("📦 Using cached MITRE data (less than 24 hours old)")
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    
    print("🌐 Fetching LIVE MITRE ATT&CK data from official servers...")
    print("   (This may take 10-30 seconds the first time)")
    
    try:
        # Connect to the MITRE ATT&CK TAXII server
        client = attack_client()
        
        # Get all enterprise techniques
        all_techniques = client.get_enterprise_techniques()
        
        # Build a clean dictionary of techniques
        mitre_data = {
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_techniques": len(all_techniques),
            "techniques": []
        }
        
        # Extract the important info from each technique
        for tech in all_techniques[:200]:  # Limit to top 200 to keep it manageable
            technique_info = {
                "id": tech.get("external_references", [{}])[0].get("external_id", "Unknown"),
                "name": tech.get("name", "Unknown"),
                "description": tech.get("description", "")[:500],  # Limit description length
                "tactic": tech.get("kill_chain_phases", [{}])[0].get("phase_name", "Unknown") if tech.get("kill_chain_phases") else "Unknown"
            }
            mitre_data["techniques"].append(technique_info)
        
        # Save to cache
        with open(CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(mitre_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Successfully fetched {len(mitre_data['techniques'])} techniques from MITRE!")
        print(f"💾 Cached to {CACHE_FILE}")
        
        return mitre_data
        
    except Exception as e:
        print(f"❌ Error fetching MITRE data: {e}")
        print("📦 Falling back to cached data...")
        
        # If API fails, try to use cached data
        if os.path.exists(CACHE_FILE):
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # If no cache exists, use the old static file
            print("⚠️ No cache available, using static mitre_context.json")
            with open('data/mitre_context.json', 'r') as f:
                return json.load(f)

def search_mitre_technique(technique_id):
    """
    Search for a specific technique by ID (e.g., 'T1059.001')
    """
    mitre_data = fetch_mitre_data()
    
    for tech in mitre_data.get("techniques", []):
        if tech.get("id") == technique_id:
            return tech
    
    return None