import json

def clean_attack_log(raw_log):
    """
    Takes a messy raw log dictionary and extracts only the important fields.
    """
    # Create a clean dictionary with only what we need
    clean_log = {
        "EventID": raw_log.get("EventID", "Unknown"),
        "User": raw_log.get("User", "Unknown"),
        "CommandLine": raw_log.get("CommandLine", "Unknown"),
        "ParentProcess": raw_log.get("ParentProcessName", "Unknown")
    }
    
    # Return it as a nicely formatted string for the AI to read
    return json.dumps(clean_log, indent=2)