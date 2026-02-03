# Bedrock AgentCore – Learn & Deploy

Learn **Amazon Bedrock AgentCore** from basics to deployment: what it is, how to set up AWS credentials, deploy an agent, and run pipelines.

---

## ⚠️ Keep your AWS keys safe

**Do not put your AWS Access Key or Secret Key in code or Git.** Use environment variables or `aws configure` (see [docs/02-setup-aws-credentials.md](docs/02-setup-aws-credentials.md)).

---

## Learning path (basic → advanced)

| Step | Doc | What you’ll do |
|------|-----|----------------|
| **1** | [01 – What is Bedrock AgentCore?](docs/01-what-is-bedrock-agentcore.md) | Understand agents, runtime, and deployment options |
| **2** | [02 – Setup AWS credentials](docs/02-setup-aws-credentials.md) | Configure Access Key / Secret Key safely |
| **3** | [03 – Quick start: deploy](docs/03-quick-start-deploy.md) | Run the agent locally and deploy to AgentCore |
| **4** | [04 – Pipelines and CI/CD](docs/04-pipelines-and-cicd.md) | Automate build and deploy (e.g. GitHub Actions) |
| **5** | [05 – Advanced topics](docs/05-advanced-topics.md) | Observability, Gateway, Memory, WebSocket |

Start with **01** and go in order.

---

## Project layout

```
Bedrock-Agent-Core-Deployment/
├── README.md                 # This file – learning index
├── requirements.txt          # Python deps (bedrock-agentcore, CLI)
├── .env.example              # Copy to .env and add your AWS keys (never commit .env)
├── .gitignore
├── docs/                     # Learning docs (01–05)
├── src/
│   ├── __init__.py
│   └── main.py               # Agent entrypoint (@app.entrypoint)
└── scripts/
    └── deploy_with_boto3.py  # Optional: deploy via boto3 (no CLI)
```

---

## Quick start (after reading docs 01 & 02)

1. **Credentials**  
   Copy `.env.example` to `.env`, add your `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`, set `AWS_DEFAULT_REGION` (e.g. `us-east-1`).  
   Or run `aws configure` and enter the same.

2. **Install**  
   ```bash
   pip install -r requirements.txt
   ```

3. **Run locally**  
   ```bash
   python -m src.main
   ```  
   In another terminal:  
   ```bash
   curl -X POST http://localhost:8080/invocations -H "Content-Type: application/json" -d '{"prompt":"Hello!"}'
   ```

4. **Deploy with CLI (recommended)**  
   ```bash
   agentcore configure -e src/main.py
   agentcore launch
   agentcore invoke '{"prompt":"Tell me a joke"}'
   ```

5. **Or deploy with Python**  
   Set `AGENTCORE_S3_BUCKET` (and optional env from script doc), then:  
   ```bash
   python scripts/deploy_with_boto3.py
   ```

---

## Documents you can create

- **Runbook** – How to deploy, rollback, and check logs (see [04 – Pipelines](docs/04-pipelines-and-cicd.md)).
- **Architecture** – One-pager: User → API → AgentCore → your code → Bedrock (see [05 – Advanced](docs/05-advanced-topics.md)).
- **API contract** – JSON schema for `POST /invocations` request/response for your frontend or API consumers.

---

## Links

- [AWS Bedrock AgentCore Developer Guide](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/)
- [Get started with AgentCore (AWS)](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-get-started-toolkit.html)
- [Bedrock AgentCore samples (GitHub)](https://github.com/awslabs/amazon-bedrock-agentcore-samples/)
