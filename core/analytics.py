import json
import os
import pandas as pd
import plotly.express as px

HISTORY_FILE = "data/analysis_history.json"

def load_history_data():
    """Loads the raw history data from the JSON file."""
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, 'r') as f:
        try:
            return json.load(f)
        except:
            return []

def generate_analytics_charts():
    """
    Analyzes the history and returns two Plotly charts:
    1. A Pie Chart of Operation Modes (Red vs Blue vs Purple)
    2. A Bar Chart of MITRE ATT&CK Tactics covered
    """
    history = load_history_data()
    
    if not history:
        return None, None  # No data to plot yet!

    # ==========================================
    # CHART 1: PIE CHART (Operation Modes)
    # ==========================================
    modes = [item['mode'] for item in history]
    df_modes = pd.DataFrame({'Mode': modes})
    mode_counts = df_modes['Mode'].value_counts().reset_index()
    mode_counts.columns = ['Mode', 'Count']
    
    # Create a beautiful pie chart with custom colors
    fig_pie = px.pie(
        mode_counts, 
        values='Count', 
        names='Mode', 
        title='Distribution of Operation Modes',
        color='Mode',
        color_discrete_map={
            'blue': '#1f77b4',     # Blue
            'red': '#d62728',      # Red
            'purple': '#9467bd',   # Purple
            'fake_log': '#ff7f0e'  # Orange
        },
        hole=0.4  # Makes it a donut chart!
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')

    # ==========================================
    # CHART 2: BAR CHART (MITRE Tactics)
    # ==========================================
    tactics = []
    for item in history:
        mode = item['mode']
        res = item['result']
        tactic = None
        
        # Extract the tactic depending on the mode
        if mode == 'blue':
            tactic = res.get('mitre_tactic')
        elif mode == 'purple':
            tactic = res.get('blue_team', {}).get('mitre_tactic')
        elif mode == 'red':
            tactic = res.get('mitre_tactic')
            
        if tactic and tactic.lower() != 'unknown':
            tactics.append(tactic)
            
    if not tactics:
        fig_bar = None
    else:
        df_tactics = pd.DataFrame({'Tactic': tactics})
        tactic_counts = df_tactics['Tactic'].value_counts().reset_index()
        tactic_counts.columns = ['Tactic', 'Count']
        
        # Create a beautiful bar chart
        fig_bar = px.bar(
            tactic_counts, 
            x='Tactic', 
            y='Count', 
            title='MITRE ATT&CK Tactics Covered',
            color='Count',
            color_continuous_scale='Reds',
            text='Count'
        )
        fig_bar.update_layout(xaxis_title="Tactic", yaxis_title="Number of Detections")
        fig_bar.update_traces(textposition='outside')

    return fig_pie, fig_bar