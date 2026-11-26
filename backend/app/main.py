import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.schemas import SummarizeRequest, SummarizeResponse, SummaryResult

app = FastAPI(title="Text Summarizer API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "backend-api"}

@app.post("/api/v1/summarize", response_model=SummarizeResponse)
async def summarize(request: SummarizeRequest):
    try:
        async with httpx.AsyncClient(timeout=190) as client:
            response = await client.post(
                f"{settings.summarizer_service_url.rstrip('/')}/summarize",
                json={"text": request.text},
            )
            response.raise_for_status()
            ai_data = response.json()
    except httpx.ConnectError as exc:
        raise HTTPException(502, f"Cannot connect to AI microservice at {settings.summarizer_service_url}. Start port 8001.") from exc
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "AI microservice timed out. Check Ollama and the model.") from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502, f"AI microservice error: {exc.response.text}") from exc

    summary = SummaryResult(**ai_data)
    email_status = "not_requested"
    email_detail = "No recipient email was supplied or email delivery was disabled."

    if request.send_email and request.recipient_email:
        if not settings.n8n_webhook_url.strip():
            email_status = "not_configured"
            email_detail = "Summary generated. Configure N8N_WEBHOOK_URL in the root .env to enable email."
        else:
            payload = {
                "recipient_email": str(request.recipient_email),
                "headline": summary.headline,
                "bullets": summary.bullets,
                "summary_text": summary.summary_text,
            }
            try:
                async with httpx.AsyncClient(timeout=settings.n8n_timeout_seconds) as client:
                    webhook_response = await client.post(settings.n8n_webhook_url, json=payload)
                    webhook_response.raise_for_status()
                email_status = "triggered"
                email_detail = "n8n accepted the webhook request. Check n8n executions and the recipient inbox."
            except httpx.ConnectError:
                email_status = "failed"
                email_detail = "Cannot connect to n8n. Check N8N_WEBHOOK_URL."
            except httpx.TimeoutException:
                email_status = "unknown"
                email_detail = "n8n timed out. Check workflow executions before retrying."
            except httpx.HTTPStatusError as exc:
                email_status = "failed"
                email_detail = f"n8n returned HTTP {exc.response.status_code}. Check the workflow URL."
    return SummarizeResponse(success=True, summary=summary, email_status=email_status, email_detail=email_detail)
