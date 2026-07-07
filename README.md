# 🛡️ Autonomous Purple Team AI

An AI-powered, multi-agent cybersecurity platform that automates Purple Team exercises. It features a Red Team agent that generates realistic attack payloads, and a Blue Team agent that instantly writes Sigma detection rules to catch them.

## 🌟 Features

- 🤝 **Purple Team Collaboration:** Automatically orchestrates Red and Blue agents to simulate and detect attacks in real-time.
- 🎭 **Fake Log Generator:** Generates realistic Windows Event Logs to test detection rules without needing a live environment.
- 📚 **RAG-Powered Blue Team:** Uses a local Vector Database (ChromaDB) to retrieve relevant Sigma rules for context.
- 🌐 **Live MITRE ATT&CK Integration:** Fetches real-time intelligence from the official MITRE API.
-  **Analytics Dashboard:** Visualizes operational history and MITRE ATT&CK tactic coverage using Plotly.
- 🐳 **Docker Ready:** Fully containerized for easy deployment anywhere.

## 🏗️ Architecture

This project uses a multi-agent architecture powered by local LLMs (Ollama):
1. **Red Agent:** Generates attack scenarios and payloads.
2. **Blue Agent:** Analyzes logs and generates Sigma detection rules.
3. **Orchestrator:** Manages the workflow and passes context between agents.
4. **Semantic Validator:** A secondary AI pass to ensure logical consistency in generated rules.

## 🛠️ Tech Stack

- **Frontend:** Streamlit
- **AI Engine:** Ollama (Qwen 2.5 Coder)
- **Vector Database:** ChromaDB
- **Data Visualization:** Plotly, Pandas
- **Deployment:** Docker

##  How to Run

### Option 1: Local Execution
1. Ensure [Ollama](https://ollama.com/) is installed and running.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the app: `streamlit run app.py`

### Option 2: Docker (Recommended)
1. Build the image: `docker build -t purple-ai-mvp .`
2. Run the container: 
   ```bash
   docker run -p 8501:8501 -e OLLAMA_URL=http://host.docker.internal:11434 purple-ai-mvp