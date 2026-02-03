# What is Amazon Bedrock AgentCore?

## Basics

**Amazon Bedrock AgentCore** is AWS’s managed platform for building, deploying, and running AI agents at scale. It sits on top of **Amazon Bedrock** (models like Claude, Llama, etc.) and adds:

- **AgentCore Runtime** – Serverless runtime where your agent code runs (similar in spirit to Lambda for agents).
- **Hosting** – No need to manage servers; AWS runs and scales your agent.
- **Tools** – Gateway, Memory, Observability, and optional Browser/other integrations.

So: **Bedrock** = foundation models; **AgentCore** = where your agent logic runs and how you deploy it.

---

## Key Concepts

| Concept | What it means |
|--------|----------------|
| **Agent** | Your application: Python code that uses an LLM (e.g. Claude) to handle prompts, tools, and workflows. |
| **AgentCore Runtime** | The environment that runs your agent code. It exposes `/invocations` (and optionally `/ping`, `/ws`) and manages sessions. |
| **Entrypoint** | The Python file and function that AgentCore calls for each request (e.g. `main.py` with `@app.entrypoint`). |
| **Deployment package** | Your agent code + dependencies, either as a **ZIP** (direct code deploy) or a **Docker image** (container deploy). |

---

## Two Ways to Deploy

### 1. Direct code deployment (recommended to start)

- You package your **Python code + dependencies** into a **ZIP**.
- Upload the ZIP to **S3**.
- AgentCore Runtime runs it (Python 3.10–3.13, **ARM64**).
- **Pros:** Fast iteration, no Docker, up to 250 MB zipped.
- **Cons:** Size limit; dependencies must be ARM64-compatible.

### 2. Container deployment

- You build a **Docker image** (ARM64), push to **ECR**.
- AgentCore runs that image.
- **Pros:** Larger payloads (up to ~1 GB), full control over OS and runtime.
- **Cons:** Slower builds and updates; you manage Docker/ECR.

For learning and most apps, start with **direct code deployment**.

---

## What Your Agent Must Provide

AgentCore expects your app to speak a simple contract:

1. **HTTP service** with at least:
   - **POST /invocations** – Receives a JSON body (e.g. `{"prompt": "..."}`), runs your agent, returns JSON.
   - **GET /ping** – Health check (optional but good practice).

2. **Implementation options:**
   - Use the **Bedrock AgentCore Python SDK** (`bedrock-agentcore`) and the `@app.entrypoint` decorator → the SDK provides `/invocations` and `/ping` for you.
   - Or implement those endpoints yourself (e.g. with Flask/FastAPI).

In this repo we use the **SDK + `@app.entrypoint`** so you get the contract for free.

---

## How It Fits Together

```
You (developer)
    → Write agent code (e.g. src/main.py with @app.entrypoint)
    → Package as ZIP (or container)
    → Upload to S3 (or ECR)
    → Create/update "Agent Runtime" in AgentCore

User or system
    → Sends request to your agent endpoint
    → AgentCore Runtime runs your code
    → Your code calls Bedrock (Claude, etc.) and returns a response
```

---

## Next Steps

- **Set up AWS credentials:** [02-setup-aws-credentials.md](02-setup-aws-credentials.md)
- **Deploy and invoke:** [03-quick-start-deploy.md](03-quick-start-deploy.md)
