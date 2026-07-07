import json
import os
from datetime import datetime

# The file where we will save our history
HISTORY_FILE = "data/analysis_history.json"

def save_to_history(mode, input_data, result):
    """
    Saves the analysis result to our local JSON database.
    """
    # Create a new record
    record = {
        "id": datetime.now().strftime("%Y%m%d_%H%M%S"),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "mode": mode, # "blue" or "red"
        "input_summary": str(input_data)[:100] + "..." if len(str(input_data)) > 100 else str(input_data),
        "result": result
    }
    
    # Load existing history (or create a new list if the file doesn't exist)
    history = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            try:
                history = json.load(f)
            except json.JSONDecodeError:
                history = []
                
    # Add the new record to the TOP of the list
    history.insert(0, record)
    
    # Save it back to the file
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)
        
    print(f"💾 Saved to history: {record['id']}")

def get_history():
    """
    Loads all past analyses from the database.
    """
    if not os.path.exists(HISTORY_FILE):
        return []
        
    with open(HISTORY_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []