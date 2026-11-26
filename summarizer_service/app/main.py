from fastapi import FastAPI, HTTPException
from app.agent import SummarizationAgent
from app.schemas import SummarizerRequest, SummaryResponse

app = FastAPI(title="AI Summarization Microservice", version="1.0.0")
agent = SummarizationAgent()

@app.get("/health")
async def health():
    return {"status": "ok", "service": "ai-summarizer"}

@app.post("/summarize", response_model=SummaryResponse)
async def summarize(request: SummarizerRequest):
    try:
        return SummaryResponse(**(await agent.run(request.text)))
    except RuntimeError as exc:
        raise HTTPException(503, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(502, str(exc)) from exc
