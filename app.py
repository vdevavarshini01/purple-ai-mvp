import streamlit as st
import json
from datetime import datetime
from core.ai_engine import analyze_attack, generate_red_team_payload, generate_fake_log
from core.db_manager import save_to_history, get_history
from core.orchestrator import run_purple_team_collaboration
from core.analytics import generate_analytics_charts  # <--- NEW IMPORT!

# 1. Page Configuration
st.set_page_config(page_title="Purple Team AI", layout="wide", page_icon="🛡️")

st.title("🛡️ Autonomous Purple Team AI")
st.markdown("---")

# 2. Create Tabs for Dashboard, History, and Analytics
tab1, tab2, tab3 = st.tabs(["🛡️ Dashboard", "🕒 History", "📊 Analytics"])

# ==========================================
# TAB 1: DASHBOARD (Red, Blue, Purple & Fake Log)
# ==========================================
with tab1:
    mode = st.radio(
        "Select Operation Mode:", 
        ["🔵 Blue Team (Detection)", "🔴 Red Team (Payload Generation)", "🟣 Purple Team (Collaboration)", "🎭 Fake Log Generator"], 
        horizontal=True
    )

    if 'result' not in st.session_state:
        st.session_state.result = None
    if 'current_mode' not in st.session_state:
        st.session_state.current_mode = None

    # --- Blue Team UI ---
    if mode == "🔵 Blue Team (Detection)":
        st.subheader("📥 Upload Attack Log")
        uploaded_file = st.file_uploader("📁 Drag and drop your .json file here, or click to browse", type=["json"])
        st.markdown("---")
        st.subheader("📝 Or Paste Log Here")
        attack_log_input = st.text_area("Paste raw JSON here:", height=150)

        if st.button("🔵 Generate Detection Rule"):
            raw_log = None
            if uploaded_file is not None:
                try: raw_log = json.load(uploaded_file)
                except Exception as e: st.error(f"Error reading file: {e}")
            elif attack_log_input:
                try: raw_log = json.loads(attack_log_input)
                except json.JSONDecodeError: st.error("❌ Invalid JSON format.")

            if raw_log:
                with st.spinner("🧠 AI is analyzing... (This takes ~20 seconds)"):
                    try:
                        result = analyze_attack(raw_log)
                        st.session_state.result = result
                        st.session_state.current_mode = "blue"
                        save_to_history("blue", raw_log, result)
                        st.success("✅ Analysis Complete & Saved to History!")
                    except Exception as e: st.error(f"❌ Error: {e}")

    # --- Red Team UI ---
    elif mode == "🔴 Red Team (Payload Generation)":
        st.subheader("🎯 Define Attack Scenario")
        scenario_input = st.text_area(
            "Describe the target or objective (e.g., 'I need to dump LSASS memory on a Windows 10 machine'):", 
            height=150
        )

        if st.button("🔴 Generate Attack Payload"):
            if scenario_input:
                with st.spinner("🔴 Red Team AI is generating payload... (This takes ~20 seconds)"):
                    try:
                        result = generate_red_team_payload(scenario_input)
                        st.session_state.result = result
                        st.session_state.current_mode = "red"
                        save_to_history("red", scenario_input, result)
                        st.success("✅ Payload Generated & Saved to History!")
                    except Exception as e: st.error(f"❌ Error: {e}")
            else:
                st.warning("Please describe a scenario first!")

    # --- Purple Team UI ---
    elif mode == "🟣 Purple Team (Collaboration)":
        st.subheader("🤝 Purple Team Collaboration")
        st.info("🟣 This mode runs BOTH Red and Blue agents automatically. The Red Agent generates an attack, then the Blue Agent instantly writes a detection rule for it!")
        
        scenario_input = st.text_area(
            "Describe the attack scenario (e.g., 'Credential dumping using Mimikatz on a domain controller'):", 
            height=150
        )

        if st.button("🟣 Run Full Purple Team Exercise"):
            if scenario_input:
                with st.spinner("🔴🔵 Purple Team is collaborating... (This takes ~40-60 seconds)"):
                    try:
                        result = run_purple_team_collaboration(scenario_input)
                        st.session_state.result = result
                        st.session_state.current_mode = "purple"
                        save_to_history("purple", scenario_input, result)
                        st.success("✅ Purple Team Exercise Complete & Saved to History!")
                    except Exception as e: st.error(f"❌ Error: {e}")
            else:
                st.warning("Please describe a scenario first!")

    # --- Fake Log Generator UI ---
    else:  # Fake Log Generator
        st.subheader("🎭 Fake Log Generator")
        st.info("🎭 Describe an attack scenario and the AI will generate a realistic Windows Event Log (JSON) that you can use to test your Blue Team detection rules!")
        
        scenario_input = st.text_area(
            "Describe the attack scenario (e.g., 'PowerShell download cradle with encoded command'):", 
            height=150
        )

        if st.button("🎭 Generate Fake Attack Log"):
            if scenario_input:
                with st.spinner("🎭 AI is generating fake log... (This takes ~15 seconds)"):
                    try:
                        result = generate_fake_log(scenario_input)
                        st.session_state.result = result
                        st.session_state.current_mode = "fake_log"
                        save_to_history("fake_log", scenario_input, result)
                        st.success("✅ Fake Log Generated & Saved to History!")
                    except Exception as e: st.error(f"❌ Error: {e}")
            else:
                st.warning("Please describe a scenario first!")

    # --- Display Results ---
    if st.session_state.result:
        st.markdown("---")
        result = st.session_state.result
        
        # Blue Team Results
        if st.session_state.current_mode == "blue":
            st.subheader("🔍 Evidence Indicators")
            for item in result.get("evidence", []): st.markdown(f"✔️ {item}")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("🎯 MITRE ATT&CK Mapping")
                st.json({"Technique ID": result.get("mitre_id"), "Tactic": result.get("mitre_tactic")})
            with col2:
                st.subheader("⚠️ Detection Gap Analysis")
                st.info(result.get("detection_gap"))
                
            st.subheader("🛠️ Generated Sigma Rule")
            sigma_rule = result.get("sigma_rule", "")
            st.code(sigma_rule, language="yaml")
            st.download_button(label="📥 Download Sigma Rule (.yaml)", data=sigma_rule, file_name="detection_rule.yaml", mime="text/yaml")

        # Red Team Results
        elif st.session_state.current_mode == "red":
            st.subheader(f"🔴 {result.get('attack_name', 'Attack Payload')}")
            st.json({"MITRE ID": result.get("mitre_id"), "Required Privileges": result.get("required_privileges")})
            
            st.subheader("⚙️ Execution Payload")
            payload = result.get("payload", "")
            st.code(payload, language="bash")
            st.download_button(label="📥 Download Payload (.txt)", data=payload, file_name="payload.txt", mime="text/plain")
            
            st.subheader("📖 Explanation")
            st.write(result.get("explanation"))
            
            st.subheader("📌 Expected Forensic Artifacts")
            for artifact in result.get("expected_artifacts", []): st.markdown(f"📌 {artifact}")

        # Purple Team Results
        elif st.session_state.current_mode == "purple":
            st.subheader("🟣 Purple Team Collaboration Results")
            st.write(f"**Scenario:** {result.get('scenario')}")
            st.markdown("---")
            
            st.subheader("🔴 Red Team: Attack Generated")
            red = result.get("red_team", {})
            st.write(f"**Attack Name:** {red.get('attack_name')}")
            st.write(f"**MITRE ID:** {red.get('mitre_id')}")
            st.write(f"**Required Privileges:** {red.get('required_privileges')}")
            st.code(red.get("payload", ""), language="bash")
            st.write(f"**Explanation:** {red.get('explanation')}")
            
            st.markdown("---")
            
            st.subheader("🔵 Blue Team: Detection Rule Generated")
            blue = result.get("blue_team", {})
            st.write("**Evidence Indicators:**")
            for item in blue.get("evidence", []): st.markdown(f"✔️ {item}")
            
            st.json({"Technique ID": blue.get("mitre_id"), "Tactic": blue.get("mitre_tactic")})
            st.info(blue.get("detection_gap"))
            st.code(blue.get("sigma_rule", ""), language="yaml")

        # Fake Log Results
        elif st.session_state.current_mode == "fake_log":
            st.subheader("🎭 Generated Fake Attack Log")
            st.write("Use this log to test your Blue Team detection rules!")
            st.markdown("---")
            
            fake_log_json = json.dumps(result, indent=2)
            st.code(fake_log_json, language="json")
            
            st.download_button(
                label="📥 Download Fake Log (.json)",
                data=fake_log_json,
                file_name="fake_attack_log.json",
                mime="application/json"
            )
            
            st.info("💡 **Tip:** Copy this JSON and paste it into the Blue Team mode to test your detection rules!")

        # ==========================================
        # FULL REPORT GENERATOR
        # ==========================================
        st.markdown("---")
        st.subheader("📄 Generate Full Report")
        st.write("Combine all findings into a single Markdown file for your records.")
        
        report_md = f"# 🛡️ Purple Team AI Analysis Report\n\n"
        report_md += f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report_md += f"**Mode:** {st.session_state.current_mode.upper()} TEAM\n\n"
        
        if st.session_state.current_mode == "blue":
            report_md += "## 🔍 Evidence Indicators\n"
            for item in result.get("evidence", []): report_md += f"- {item}\n"
            report_md += f"\n## 🎯 MITRE ATT&CK Mapping\n- **ID:** {result.get('mitre_id')}\n- **Tactic:** {result.get('mitre_tactic')}\n"
            report_md += f"\n## ⚠️ Detection Gap Analysis\n{result.get('detection_gap')}\n"
            report_md += f"\n## 🛠️ Generated Sigma Rule\n```yaml\n{result.get('sigma_rule', '')}\n```\n"
        elif st.session_state.current_mode == "red":
            report_md += f"## 🔴 Attack: {result.get('attack_name', 'Payload')}\n"
            report_md += f"- **MITRE ID:** {result.get('mitre_id')}\n- **Required Privileges:** {result.get('required_privileges')}\n"
            report_md += f"\n## ⚙️ Execution Payload\n```bash\n{result.get('payload', '')}\n```\n"
            report_md += f"\n## 📖 Explanation\n{result.get('explanation')}\n"
            report_md += f"\n## 📌 Expected Forensic Artifacts\n"
            for artifact in result.get("expected_artifacts", []): report_md += f"- {artifact}\n"
        elif st.session_state.current_mode == "purple":
            report_md += f"## 🟣 Scenario\n{result.get('scenario')}\n\n"
            red = result.get("red_team", {})
            report_md += f"## 🔴 Red Team Attack\n"
            report_md += f"- **Attack Name:** {red.get('attack_name')}\n"
            report_md += f"- **MITRE ID:** {red.get('mitre_id')}\n"
            report_md += f"- **Privileges:** {red.get('required_privileges')}\n"
            report_md += f"\n```bash\n{red.get('payload', '')}\n```\n"
            report_md += f"\n{red.get('explanation')}\n\n"
            
            blue = result.get("blue_team", {})
            report_md += f"## 🔵 Blue Team Detection\n"
            report_md += f"### Evidence Indicators\n"
            for item in blue.get("evidence", []): report_md += f"- {item}\n"
            report_md += f"\n**MITRE ID:** {blue.get('mitre_id')}\n"
            report_md += f"**Tactic:** {blue.get('mitre_tactic')}\n"
            report_md += f"\n### Detection Gap\n{blue.get('detection_gap')}\n"
            report_md += f"\n```yaml\n{blue.get('sigma_rule', '')}\n```\n"
        elif st.session_state.current_mode == "fake_log":
            report_md += f"## 🎭 Fake Attack Log\n\n"
            report_md += f"```json\n{json.dumps(result, indent=2)}\n```\n"

        st.download_button(
            label="📥 Download Full Report (.md)",
            data=report_md,
            file_name="purple_team_report.md",
            mime="text/markdown"
        )

# ==========================================
# TAB 2: HISTORY
# ==========================================
with tab2:
    st.subheader("🕒 Analysis History")
    st.markdown("All your past operations are saved here.")
    
    history = get_history()
    
    if not history:
        st.info("No history yet. Run an analysis in the Dashboard tab to get started!")
    else:
        for item in history:
            mode_label = item['mode'].upper().replace('_', ' ')
            with st.expander(f"📅 {item['timestamp']} - {mode_label}", expanded=False):
                st.write(f"**Input Summary:** {item['input_summary']}")
                st.markdown("---")
                
                if item['mode'] == 'blue':
                    st.json({"MITRE ID": item['result'].get('mitre_id')})
                    st.code(item['result'].get('sigma_rule', ''), language='yaml')
                elif item['mode'] == 'red':
                    st.json({"MITRE ID": item['result'].get('mitre_id')})
                    st.code(item['result'].get('payload', ''), language='bash')
                elif item['mode'] == 'purple':
                    st.write("**Red Team:**")
                    st.json({"MITRE ID": item['result']['red_team'].get('mitre_id')})
                    st.write("**Blue Team:**")
                    st.json({"MITRE ID": item['result']['blue_team'].get('mitre_id')})
                elif item['mode'] == 'fake_log':
                    st.code(json.dumps(item['result'], indent=2), language='json')

# ==========================================
# TAB 3: ANALYTICS (NEW!)
# ==========================================
with tab3:
    st.subheader("📊 Security Analytics Dashboard")
    st.markdown("Visual insights into your Purple Team operations and MITRE ATT&CK coverage.")
    st.markdown("---")
    
    # Generate the charts
    fig_pie, fig_bar = generate_analytics_charts()
    
    if fig_pie is None:
        st.info("📊 No data available yet. Run some analyses in the Dashboard to see your analytics!")
    else:
        # Display the Pie Chart
        st.plotly_chart(fig_pie, use_container_width=True)
        
        st.markdown("---")
        
        # Display the Bar Chart (if we have tactic data)
        if fig_bar is not None:
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("📊 No MITRE Tactic data found in your history yet.")