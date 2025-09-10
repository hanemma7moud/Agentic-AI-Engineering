# app.py
import asyncio
from fastapi import FastAPI
from pydantic import BaseModel
from openai import AsyncOpenAI
import httpx

app = FastAPI()

# Strategy classes for LLMs
class LLMClient:
    async def ask(self, question: str) -> str:
        raise NotImplementedError

class OpenAILLM(LLMClient):
    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)
    async def ask(self, question: str) -> str:
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role":"user","content":question}]
        )
        return response.choices[0].message.content

class AnthropicLLM(LLMClient):
    def __init__(self, api_key: str):
        self.api_key = api_key
    async def ask(self, question: str) -> str:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={"x-api-key": self.api_key},
                json={
                    "model":"claude-3-haiku-20240307",
                    "messages":[{"role":"user","content":question}]
                }
            )
            return resp.json()["content"][0]["text"]

class MistralLLM(LLMClient):
    def __init__(self, api_key: str):
        self.api_key = api_key
    async def ask(self, question: str) -> str:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.mistral.ai/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model":"mistral-medium",
                    "messages":[{"role":"user","content":question}]
                }
            )
            return resp.json()["choices"][0]["message"]["content"]

# Evaluator (judge LLM)
class Evaluator:
    def __init__(self, api_key: str):
        self.client = AsyncOpenAI(api_key=api_key)
    async def decide(self, question: str, answers: dict) -> str:
        joined = "\n\n".join([f"{k}: {v}" for k,v in answers.items()])
        eval_prompt = f"""
You are a strict judge. The question was: {question}

Here are the answers:
{joined}

Which answer is the best? Reply ONLY with the LLM name.
"""
        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role":"user","content":eval_prompt}]
        )
        return response.choices[0].message.content.strip()

# Schema
class QuestionRequest(BaseModel):
    question: str

@app.post("/ask")
async def ask_question(payload: QuestionRequest):
    question = payload.question

    # Instantiate LLMs
    llms = {
        "OpenAI": OpenAILLM(api_key="OPENAI_KEY"),
        "Anthropic": AnthropicLLM(api_key="ANTHROPIC_KEY"),
        "Mistral": MistralLLM(api_key="MISTRAL_KEY")
    }

    # Run fan-out queries
    results = await asyncio.gather(*[llm.ask(question) for llm in llms.values()])
    answers = dict(zip(llms.keys(), results))

    # Judge
    judge = Evaluator(api_key="OPENAI_KEY")
    winner = await judge.decide(question, answers)

    # Notification (simple print, can be Slack/email)
    print(f"🏆 Winner: {winner}")

    return {"answers": answers, "winner": winner}
