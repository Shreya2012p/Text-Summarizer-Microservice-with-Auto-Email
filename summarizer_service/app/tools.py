from app.glossary import retrieve_glossary
from app.prompt import build_prompt
from app.llm import generate_summary

class SummarizationTool:
    name = "summarize_text"

    async def run(self, text: str):
        retrieved = retrieve_glossary(text)
        prompt = build_prompt(text, retrieved)
        result = await generate_summary(prompt)
        headline = str(result.get("headline", "")).strip()
        bullets = result.get("bullets", [])
        if not headline or not isinstance(bullets, list) or len(bullets) != 3:
            raise ValueError("LLM output must contain a headline and exactly three bullets.")
        bullets = [str(b).strip() for b in bullets]
        if any(not b for b in bullets):
            raise ValueError("LLM returned an empty bullet.")
        summary_text = headline + "\n\n" + "\n".join(f"• {b}" for b in bullets)
        return {"headline": headline, "bullets": bullets, "summary_text": summary_text,
                "retrieved_terms": [item["term"] for item in retrieved]}
