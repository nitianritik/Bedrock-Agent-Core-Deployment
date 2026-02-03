# Quick Start: Deploy Your Agent to Bedrock AgentCore

This guide gets your first agent running in AgentCore in a few steps.

---

## Prerequisites

- **Python 3.10+** (3.11 or 3.12 recommended)
- **AWS credentials** configured (see [02-setup-aws-credentials.md](02-setup-aws-credentials.md))
- **Bedrock model access** enabled in the AWS console for at least one model (e.g. Claude)

---

## Step 1: Install dependencies

From the project root:

```bash
pip install -r requirements.txt
```

Or with uv:

```bash
uv pip install -r requirements.txt
```

This installs `bedrock-agentcore` (SDK) and `bedrock-agentcore-starter-toolkit` (CLI).

---

## Step 2: (Optional) Run the agent locally

Our agent entrypoint is `src/main.py`. To run it locally:

```bash
# From project root
python -m src.main
```

By default the SDK serves:

- **POST http://localhost:8080/invocations** – agent logic
- **GET http://localhost:8080/ping** – health check

Test with:

```bash
curl -X POST http://localhost:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Hello!"}'
```

You should get a JSON response with a `result` field. Stop the server with `Ctrl+C`.

---

## Step 3: Deploy with the AgentCore CLI (recommended)

The starter toolkit can create a ZIP from your code, upload it to S3, and create/update the Agent Runtime.

1. **Configure the agent** (points CLI to your entrypoint and runtime settings):

   ```bash
   agentcore configure -e src/main.py
   ```

   Follow the prompts (agent name, region, bucket, runtime version, etc.). This writes/updates `.bedrock_agentcore.yaml` in the project.

2. **Deploy (create or update runtime):**

   ```bash
   agentcore launch
   ```

   Or, if your toolkit version uses:

   ```bash
   agentcore deploy
   ```

   The first run may take a few minutes (upload + dependency install in the runtime). Later updates are faster.

3. **Invoke the deployed agent:**

   ```bash
   agentcore invoke '{"prompt": "Tell me a short joke"}'
   ```

   You should see the model’s response in the output.

---

## Step 4: Alternative – deploy with Python (boto3)

If you prefer to deploy without the CLI or from a script, use the `scripts/deploy_with_boto3.py` script. It:

1. Zips your `src/` and dependencies (or a pre-built package).
2. Uploads the ZIP to an S3 bucket.
3. Calls `bedrock-agentcore-control` to create or update an Agent Runtime.

Before running:

- Set `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, and `AWS_DEFAULT_REGION` (or use `aws configure`).
- Create an S3 bucket and set its name (and optional prefix) in the script or via env.
- Ensure your IAM user/role has permissions for S3, `bedrock-agentcore-control`, and the execution role used by the runtime.

Run:

```bash
python scripts/deploy_with_boto3.py
```

Then use the same `agentcore invoke` (or the AgentCore API) to call the agent.

---

## What gets deployed?

- **Direct code deployment:** Your Python files plus dependencies are packaged into a **ZIP** (max 250 MB zipped). The ZIP must be built for **ARM64** and the Python version supported by AgentCore (e.g. 3.11, 3.12). The starter toolkit handles this when you use `agentcore launch` / `agentcore deploy`.
- **Entrypoint:** AgentCore runs the command you configured (e.g. `python main.py` or `opentelemetry-instrument main.py`). That process must listen on the port AgentCore provides and implement `/invocations` (and ideally `/ping`). The SDK’s `app.run()` does this when you run `main.py`.

---

## Troubleshooting

- **“Port 8080 in use”** – Only for local run. Stop other apps on 8080 or change the port in your local `app.run()`.
- **“Access Denied” / 403** – Check AWS credentials and IAM permissions for Bedrock and AgentCore (and S3 for the deployment bucket).
- **“Model not found” / model access** – In AWS Console → Bedrock → Model access, enable the model you’re using (e.g. Claude).
- **Region** – Use a region where both Bedrock and AgentCore are available (e.g. `us-east-1`, `us-west-2`).

Next: [04-pipelines-and-cicd.md](04-pipelines-and-cicd.md) — automate deploy with pipelines.
