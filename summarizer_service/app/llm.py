import json, re, httpx
from app.config import settings

def parse_json(content: str):
    content = content.strip()
    content = re.sub(r"^```(?:json)?\s*", "", content, flags=re.I)
    content = re.sub(r"\s*```$", "", content)
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, flags=re.S)
        if not match:
            raise ValueError("LLM did not return valid JSON.")
        return json.loads(match.group(0))

async def generate_summary(prompt: str):
    url = f"{settings.ollama_base_url.rstrip('/')}/api/generate"
    payload = {"model": settings.ollama_model, "prompt": prompt,
               "stream": False, "format": "json", "options": {"temperature": 0.2}}
    try:
        async with httpx.AsyncClient(timeout=settings.ollama_timeout_seconds) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
    except httpx.ConnectError as exc:
        raise RuntimeError(f"Cannot connect to Ollama at {settings.ollama_base_url}. Start Ollama and verify the URL.") from exc
    except httpx.TimeoutException as exc:
        raise RuntimeError("Ollama timed out. Check that llama3.2 is downloaded.") from exc
    return parse_json(response.json().get("response", ""))
