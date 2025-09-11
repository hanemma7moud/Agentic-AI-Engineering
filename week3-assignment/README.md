# 🤖 LLM Battle Arena

This project is an **Agentic AI application** that compares answers from multiple OpenAI LLMs and selects the best one using a judge LLM.  

- Ask any question once.
- Three different OpenAI models answer independently.
- A **judge model** evaluates the answers and decides the **winner**.
- Results are displayed in a clean Gradio interface.

---

## 🚀 Features
- **Multi-LLM Orchestration** → same prompt sent to multiple OpenAI models.  
- **Evaluation Agent** → a judge LLM selects the best answer.  
- **Guardrails** → enforced JSON output for structured responses.  
- **Gradio UI** → simple interactive interface.  
- **Design Patterns Used**:
  - Strategy Pattern → abstracted LLM clients.  
  - Fan-out/Fan-in (Aggregator) → parallel queries.  
  - Evaluator Pattern → judge agent decides the winner.  
  - Observer Pattern → notification/logging (extendable).  

---

## 🛠️ Tech Stack
- [OpenAI API](https://platform.openai.com/)  
- [Gradio](https://www.gradio.app/) for the web UI  
- [Python 3.10+](https://www.python.org/)  

---

## 📦 Installation

Clone the repository:
```bash
git clone https://github.com/your-username/llm-battle-arena.git
cd llm-battle-arena

Create a virtual environment and install dependencies:
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

Set your OpenAI API key as an environment variable:
export OPENAI_API_KEY="your_api_key_here" #bash
setx OPENAI_API_KEY "your_api_key_here" #powershell


