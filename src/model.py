"""One small door to the language model. Every call is logged by llm_log.py."""
import json
import os
import re

from dotenv import load_dotenv

from src.llm_log import logged_call


OPENROUTER = "https://openrouter.ai/api/v1"


def ask_model(purpose, instructions, content):
    """Send one request to the chat model named in .env and return its text.

    Any service that speaks the OpenAI format works: set BASE_URL, API_KEY and MODEL.
    When the service says "too many requests", the client waits and tries again.
    """
    from openai import OpenAI

    load_dotenv()
    key = os.getenv("API_KEY") or os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("MODEL")
    if not key or not model:
        raise SystemExit("Set API_KEY and MODEL in your .env file first.")
    client = OpenAI(api_key=key, base_url=os.getenv("BASE_URL") or OPENROUTER, max_retries=12)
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
