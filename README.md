# AI Council Debate Chamber

A multi-agent AI debate system where 6 AI council agents debate a user-submitted question over multiple rounds, vote each round, and produce a final verdict.

## Features
- **100% Local**: Powered by Ollama running locally. No data leaves your machine.
- **Multi-Agent**: Features 6 distinct AI personalities (Analyst, Critic, Engineer, Optimist, Conspiracist, and Judge).
- **Interactive UI**: Built with Streamlit for a clean, real-time debate experience.

## Prerequisites
1. Install [Ollama](https://ollama.com/download)
2. Pull a model (e.g., `llama3`):
   ```bash
   ollama run llama3
   ```
3. Install Python requirements:
   ```bash
   pip install streamlit requests
   ```

## Running the App
1. Ensure Ollama is running in the background.
2. Start the Streamlit application:
   ```bash
   streamlit run app.py
   ```
3. Open the provided Local URL in your web browser (usually `http://localhost:8501`).
