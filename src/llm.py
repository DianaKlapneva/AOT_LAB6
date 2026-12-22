# src/llm.py
import json
import time
from openai import OpenAI


OPENROUTER_API_KEY = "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"

def _client():
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=OPENROUTER_API_KEY,
        default_headers={
            "HTTP-Referer": "https://localhost",
            "X-OpenRouter-Title": "AI-Detective-Lab",
        },
    )

def call_llm(
    question: str,
    context: str,
    question_id: str,
    model: str = "google/gemma-4-26b-a4b-it:free",
    temperature: float = 0.0,
    top_p: float = 1.0,
    max_tokens: int = 800,
):
    system = open("prompts/system.md", encoding="utf-8").read()
    user = f"Вопрос: {question}\n\nКонтекст (claims):\n{context}"

    raw = ""
    meta = {"tokens": 0, "seconds": 0.0, "error": None, "model": model}
    t0 = time.time()

    try:
        resp = _client().chat.completions.create(
            model=model,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        raw = resp.choices[0].message.content
        meta["tokens"] = resp.usage.total_tokens if resp.usage else 0
        meta["model"] = resp.model
    except Exception as e:
        meta["error"] = str(e)
        meta["seconds"] = round(time.time() - t0, 2)
        return None, raw, meta

    meta["seconds"] = round(time.time() - t0, 2)

    for attempt in range(2):
        try:
            data = json.loads(raw)
            data["question_id"] = question_id
            from src.schemas import ModelAnswer
            return ModelAnswer(**data), raw, meta
        except Exception as e:
            if attempt == 0:
                try:
                    fix = _client().chat.completions.create(
                        model=model,
                        temperature=0,
                        max_tokens=max_tokens,
                        messages=[{"role": "user", "content": f"Исправь этот JSON, верни только корректный JSON без пояснений:\n{raw}"}],
                    )
                    raw = fix.choices[0].message.content
                except Exception:
                    break
            else:
                meta["error"] = f"invalid JSON: {e}"
    return None, raw, meta