## Text Summarizer Microservice with Auto-Email

A full-stack AI text summarization application that turns long text into a concise summary and can optionally email the result to a recipient. It combines a React + Vite frontend, a FastAPI backend, a separate AI summarization microservice, Ollama running a local LLM, and n8n automation for email delivery.

> **Privacy-first demo:** This project runs the language model locally through Ollama. It does not use ChatGPT or the OpenAI API. Email delivery is optional and requires configuring n8n and an SMTP account.

## Features

- Paste text and generate a concise summary.
- Receive a headline and exactly three summary bullet points (the AI service is prompted for this format).
- Optionally provide a recipient email address and trigger delivery of the summary.
- Local LLM inference with Ollama and the `llama3.2` model.
- Separate API gateway and AI microservice using FastAPI.
- Request/response validation with Pydantic.
- A small phrase-matching glossary for adding context to the prompt (lightweight glossary/RAG demonstration; no embeddings or vector database).
- A scoped single-agent pattern that delegates to a summarization tool.
- n8n webhook workflow for email automation using SMTP credentials.
- Health-check endpoints for both Python services.

## Architecture

```text
React + Vite (frontend :5173)
        |
        | /api requests (Vite proxy)
        v
FastAPI Backend / API Gateway (:8000)
        |
        | HTTP request
        v
AI Summarization Microservice (:8001)
        |
        | prompt + local glossary context
        v
Ollama + Llama 3.2 (:11434)

Backend (optional email trigger)
        |
        | webhook POST
        v
n8n Workflow (:5678 or n8n Cloud)
        |
        | SMTP
        v
Recipient's Email Inbox
```

### What happens when you summarize?

1. The user enters text in the frontend and optionally enters an email address.
2. The frontend sends the request to the backend API.
3. The backend validates the request and calls the AI summarization service.
4. The summarization service builds a prompt, adds relevant phrase-matched glossary context, and calls Ollama.
5. Ollama generates structured summary output; the AI service returns it to the backend.
6. The backend returns the summary to the frontend.
7. If email is enabled and a recipient address is supplied, the backend posts the summary payload to the n8n webhook.
8. n8n sends the email using the configured SMTP credential.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 18, Vite, JavaScript, CSS |
| Backend API | Python, FastAPI, Pydantic, HTTPX |
| AI Microservice | Python, FastAPI, prompt engineering, scoped agent/tool |
| Local LLM | Ollama, Llama 3.2 |
| Automation | n8n, Webhook, SMTP email node |
| Local workflow hosting | Docker Compose (n8n) |

## Project Structure

```text
text-summarizer-microservice-auto-email/
├── backend/
│   ├── app/
│   │   ├── main.py              # API gateway endpoints and email webhook trigger
│   │   ├── schemas.py           # Backend request/response models
│   │   ├── config.py            # Environment-based configuration
│   │   └── __init__.py
│   └── requirements.txt
├── summarizer_service/
│   ├── app/
│   │   ├── main.py              # AI service endpoints
│   │   ├── agent.py             # Scoped agent
│   │   ├── tools.py             # Summarization tool
│   │   ├── llm.py               # Ollama client and JSON parsing
│   │   ├── prompt.py             # Prompt construction
│   │   ├── glossary.py            # Phrase-matching glossary context
│   │   ├── schemas.py             # AI service models
│   │   ├── config.py              # AI service configuration
│   │   └── __init__.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx               # Main UI
│   │   ├── main.jsx              # React entry point
│   │   └── styles.css             # UI styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── n8n/
│   └── text-summary-email-workflow.json
├── docker-compose.yml             # n8n local deployment
├── .env.example                  # Environment variable template
└── README.md
```

## Prerequisites

- Windows 10/11 (instructions below use PowerShell; other operating systems may need adjusted commands)
- Python 3.10 or newer
- Node.js 20 LTS and npm
- [Ollama](https://ollama.com/download)
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) for local n8n, **or** an n8n Cloud account
- An SMTP provider/account if you want email sending

## Setup and Run (Windows / PowerShell)

### 1. Extract and open the project

Extract the ZIP archive, open the `text-summarizer-microservice-auto-email` project folder in VS Code, and open a terminal at the project root.

Copy the environment file template:

```powershell
Copy-Item .env.example .env
```

Keep `.env` private. Do not commit credentials or private webhook URLs.

### 2. Install and start Ollama

Install Ollama from [ollama.com/download](https://ollama.com/download), then pull the model:

```powershell
ollama pull llama3.2
```

Run the model to verify it works:

```powershell
ollama run llama3.2
```

Ask it a test question, then enter `/bye`. Keep Ollama running in the background. Confirm that this URL responds:


- `http://localhost:11434/api/tags`

### 3. Create a Python virtual environment

From the project root:

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this in the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 4. Start the AI summarization microservice (Terminal 1)

From the project root, with the virtual environment activated:

```powershell
py -m pip install -r summarizer_service\requirements.txt
py -m uvicorn app.main:app --app-dir summarizer_service --reload --port 8001
```

Service health check:

- `http://127.0.0.1:8001/health`

### 5. Start the backend API (Terminal 2)

Open a **second terminal** at the project root and activate the same virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
py -m pip install -r backend\requirements.txt
py -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

Backend health check:

- `http://127.0.0.1:8000/health`

Interactive API docs:

- `http://127.0.0.1:8000/docs`

### 6. Start the frontend (Terminal 3)

Open a third terminal, move into the frontend folder, and install dependencies:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in your terminal. It is usually:

- `http://localhost:5173`

The Vite development server proxies `/api` requests to the backend at port `8000`. Keep the three services running while testing the application.

## Optional: Configure Email Automation with n8n
Email automation is optional. Summarization can be tested without n8n or SMTP configuration.

### Option A — n8n Cloud

1. Create/sign in to an n8n Cloud account: [n8n.io](https://n8n.io/).
2. Import the workflow JSON file located at `n8n/text-summary-email-workflow.json`.
3. Configure the **Send Summary Email** node with your SMTP credential in n8n.
4. Activate the workflow.
5. Copy the Production Webhook URL provided by n8n.

### Option B — Run n8n locally with Docker Compose

Install and launch Docker Desktop. From the project root run:

```powershell
docker compose up -d n8n
```

Open n8n:

- `http://localhost:5678`

Complete the initial setup, then import `n8n/text-summary-email-workflow.json`. Configure the SMTP credential on the **Send Summary Email** node and activate the workflow. Copy the production webhook URL shown by n8n. For local n8n, it is typically:

- `http://localhost:5678/webhook/text-summary-email`

Use the exact URL displayed by your n8n workflow, rather than assuming the example is correct.

### Set the webhook URL in `.env`

Edit the root `.env` file and set the value to your production webhook URL:

```env
N8N_WEBHOOK_URL=http://localhost:5678/webhook/text-summary-email
```

For n8n Cloud, use your cloud production URL instead. Restart the backend after changing `.env` so it loads the updated configuration.

The webhook payload contains:

- `recipient_email`
- `headline`
- `bullets`
- `summary_text`

Store SMTP credentials in n8n's credential manager. **Do not place SMTP passwords, API keys, or private webhook URLs in frontend code or source control.**

## How to Use

1. Open the frontend in your browser.
2. Paste text into the summarization input (the application validates the text; provide at least 50 characters for a meaningful test).
3. Click **Generate Summary**.
4. Review the headline and three bullet points.
5. To email the summary, enter a valid recipient email address and enable/request email delivery in the interface.
6. Check the email inbox and spam/junk folder. If the email does not arrive, inspect the n8n workflow execution history.

## API Endpoints

### Backend API — `http://127.0.0.1:8000`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Backend health status |
| `POST` | `/api/v1/summarize` | Generate a summary and optionally trigger email delivery |
| — | `/docs` | Interactive Swagger API documentation |

### AI Microservice — `http://127.0.0.1:8001`

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | AI summarizer health status |
| `POST` | `/summarize` | Generate a summary using the local LLM |

## Environment Variables

The root `.env.example` contains these configuration variables:

| Variable | Default / Example | Purpose |
|---|---|---|
| `SUMMARIZER_SERVICE_URL` | `http://127.0.0.1:8001` | Backend URL for the AI microservice |
| `OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama server address |
| `OLLAMA_MODEL` | `llama3.2` | Ollama model to use |
| `OLLAMA_TIMEOUT_SECONDS` | `180` | Timeout for LLM generation |
| `N8N_WEBHOOK_URL` | Empty by default | n8n webhook URL for optional email workflow |
| `N8N_TIMEOUT_SECONDS` | `20` | Timeout for the n8n webhook request |

## Testing the Email Workflow

Before testing end-to-end, verify:

- [ ] Ollama is running and `llama3.2` is downloaded.
- [ ] AI microservice is running on port `8001`.
- [ ] Backend is running on port `8000`.
- [ ] Frontend is running on port `5173`.
- [ ] n8n is running (local or cloud), workflow is imported and active.
- [ ] SMTP credential is configured in n8n.
- [ ] `.env` contains the correct production webhook URL and the backend has been restarted.

Then submit text and a valid recipient email in the UI. The summary should display in the app. The backend email status `triggered` means the webhook accepted the request; it does **not** guarantee final email delivery. Check the n8n execution and the recipient inbox/spam folder to verify delivery.

## Troubleshooting

| Problem | What to check / try |
|---|---|
| `npm` is not recognized | Install Node.js LTS, restart VS Code/terminal, and verify `node --version` and `npm --version`. |
| Python command not recognized | Install Python 3.10+ and verify `py --version`. |
| PowerShell refuses venv activation | Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again. |
| Port `8001` connection refused | Start the AI microservice terminal and confirm its health URL. |
| Port `8000` connection refused | Start the backend terminal and confirm its health URL. |
| Ollama port `11434` connection refused | Start Ollama; check `ollama list` and `http://localhost:11434/api/tags`. |
| Model is missing | Run `ollama pull llama3.2`. |
| AI service cannot connect to Ollama | Check `OLLAMA_BASE_URL` in `.env`, Ollama availability, and the model name. |
| n8n webhook cannot be reached | Verify the copied production webhook URL, workflow activation, n8n availability, and `N8N_WEBHOOK_URL`; restart the backend after editing `.env`. |
| Summary works, email doesn't arrive | Confirm SMTP credentials, workflow execution, webhook URL, recipient address, and spam/junk folder. |
| Email status says `triggered` | This means n8n accepted the webhook. Check the n8n execution result for final email-delivery status. |

## Workshop / Learning Concepts Demonstrated

- **Prompt Engineering:** Structured prompt, few-shot examples, and JSON output format.
- **Python Backend Engineering:** FastAPI endpoints, Pydantic validation, HTTPX service-to-service requests, configuration management.
- **Microservices:** Separating the API gateway from the AI summarization service.
- **Local LLM Integration:** Calling Ollama's local generation API.
- **Lightweight RAG-style context:** Phrase-matching a local glossary and injecting relevant context into the prompt. This is not embedding-based retrieval and does not use a vector store.
- **Agent / Tool Pattern:** A narrowly scoped agent delegates to a summarization tool; it is not an autonomous multi-agent system.
- **Workflow Automation:** n8n webhook and SMTP email node.
- **Frontend Development:** React components, Vite development server, API proxy, and responsive styling.
<img width="880" height="322" alt="image" src="https://github.com/user-attachments/assets/4c8376bb-b432-4ce0-83da-2ba60dba173d" />

## Limitations and Future Improvements

This project is designed as a learning/demo application. Before production use, consider adding:

- Authentication and authorization
- Rate limiting and abuse prevention
- Background jobs/queue for email and long-running generation
- Retry logic and idempotency for webhook delivery
- Structured logs, monitoring, and tracing
- Stronger validation and size limits for text input
- Secure deployment configuration and secret management
- Automated tests for frontend, backend, microservice, and workflow
- Embedding-based retrieval with a vector database if a larger knowledge base is required
- More robust email delivery tracking

## License

No license has been specified. If you plan to make this repository public or allow reuse, add a license file and choose an appropriate license.
