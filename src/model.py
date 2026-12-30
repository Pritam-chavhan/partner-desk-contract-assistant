"""One small door to the language model. Every call is logged by llm_log.py."""
import json
import os
import re

from dotenv import load_dotenv

from src.llm_log import logged_call


def ask_model(purpose, instructions, content):
    """Send one request to the chat model on OpenRouter and return its text."""
    from openai import OpenAI

    load_dotenv()
    key, model = os.getenv("OPENROUTER_API_KEY"), os.getenv("MODEL")
    if not key or not model:
        raise SystemExit("Set OPENROUTER_API_KEY and MODEL in your .env file first.")
    client = OpenAI(api_key=key, base_url="https://openrouter.ai/api/v1")
    reply = logged_call(
        purpose, client.chat.completions.create,
        model=model, temperature=0,
        messages=[{"role": "system", "content": instructions},
                  {"role": "user", "content": content}],
    )
    return reply.choices[0].message.content or ""


def read_json(reply):
    """Models sometimes wrap JSON in extra text. Take the object out, or return {}."""
    match = re.search(r"\{.*\}", reply, re.S)
    try:
        value = json.loads(match.group()) if match else {}
    except json.JSONDecodeError:
        value = {}
    return value if isinstance(value, dict) else {}
