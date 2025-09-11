import gradio as gr
from openai import OpenAI
import asyncio
import json

# OpenAI client (sync, but we'll wrap async)
client = OpenAI(api_key="YOUR_OPENAI_KEY")

# Define models
MODELS = {
    "GPT-4o": "gpt-4o",
    "GPT-4o-mini": "gpt-4o-mini",
    "GPT-3.5": "gpt-3.5-turbo"
}

# Async call to query one model
async def query_model(model: str, question: str) -> str:
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role":"user","content":question}]
    )
    return resp.choices[0].message.content

# Judge function
async def judge(question: str, answers: dict) -> str:
    # Build JSON string of answers
    answers_json = json.dumps(answers, indent=2)

    judge_prompt = f"""
You are a strict evaluator. The question was:

{question}

Here are the answers (JSON):
{answers_json}

Choose the best answer. 
Reply ONLY in this JSON format:
{{
  "winner": "MODEL_NAME"
}}
MODEL_NAME must be exactly one of: {list(answers.keys())}
"""

    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role":"user","content":judge_prompt}],
        response_format={ "type": "json_object" }  # Guardrail
    )
    decision = resp.choices[0].message.content
    return decision

# Orchestrator
async def orchestrate(question: str):
    # Fan-out queries
    tasks = [query_model(model, question) for model in MODELS.values()]
    results = await asyncio.gather(*tasks)

    # Collect answers
    answers = dict(zip(MODELS.keys(), results))

    # Judge
    decision = await judge(question, answers)
    decision_json = json.loads(decision)

    return answers, decision_json

# Gradio UI wrapper
def run_pipeline(question):
    answers, decision = asyncio.run(orchestrate(question))
    winner = decision["winner"]

    output = f"🏆 **Winner: {winner}**\n\n"
    for model, ans in answers.items():
        highlight = "🔹" if model == winner else "▫️"
        output += f"{highlight} **{model}**:\n{ans}\n\n"
    return output

# Gradio interface
iface = gr.Interface(
    fn=run_pipeline,
    inputs=gr.Textbox(label="Ask a Question"),
    outputs=gr.Markdown(label="Results"),
    title="LLM Battle Arena",
    description="Ask a question → 3 OpenAI models answer → Judge decides the winner."
)

if __name__ == "__main__":
    iface.launch()
