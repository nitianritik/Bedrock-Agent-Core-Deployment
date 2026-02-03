# Pipelines and CI/CD for Bedrock AgentCore

A **pipeline** here means an automated flow: **code → test → build → deploy** to AgentCore, so every change (or every release) goes through the same steps.

---

## What a pipeline does for AgentCore

1. **Checkout** – Get your agent code from Git.
2. **Install** – Install Python and dependencies (e.g. from `requirements.txt`).
3. **Test** – Run unit/integration tests (optional but recommended).
4. **Build** – Create the deployment package:
   - **Direct deploy:** ZIP of `src/` + dependencies (ARM64-compatible if you have native deps).
   - **Container:** Build Docker image and push to ECR.
5. **Deploy** – Upload ZIP to S3 (or push image to ECR) and call AgentCore APIs to create/update the Agent Runtime.
6. **Smoke test** – Optionally invoke the agent once to verify it responds.

---

## Pipeline options

### 1. GitHub Actions

Example workflow that builds a ZIP and deploys with AWS CLI/boto3:

```yaml
# .github/workflows/deploy-agentcore.yml
name: Deploy to AgentCore

on:
  push:
    branches: [main]

env:
  AWS_REGION: us-east-1

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: pip install -r requirements.txt

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}

      - name: Build deployment package (example: zip src + deps)
        run: |
          mkdir -p pkg
          pip install -r requirements.txt -t pkg/
          cp -r src pkg/
          cd pkg && zip -r ../deploy.zip . && cd ..

      - name: Upload to S3
        run: |
          aws s3 cp deploy.zip s3://YOUR_BUCKET/YOUR_PREFIX/deploy.zip

      - name: Update AgentCore Runtime
        run: |
          aws bedrock-agentcore-control update-agent-runtime \
            --agent-runtime-id YOUR_RUNTIME_ID \
            --agent-runtime-artifact '{"codeConfiguration":{...}}'
```

You’d store `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` in GitHub **Secrets** and fill in bucket, prefix, and `update-agent-runtime` payload (or use a script that calls boto3).

For **ARM64** dependencies, use a matrix build or a dedicated ARM runner so the ZIP is built for the correct architecture.

---

### 2. AWS CodePipeline + CodeBuild

- **Source:** GitHub or S3.
- **Build:** CodeBuild project that:
  - Installs Python and dependencies.
  - Builds the ZIP (or Docker image).
  - Uploads to S3 (or ECR).
- **Deploy:** CodeBuild or Lambda that calls `bedrock-agentcore-control` `CreateAgentRuntime` / `UpdateAgentRuntime` with the new S3 (or ECR) artifact.

You can define the pipeline in the AWS Console or with CloudFormation/CDK.

---

### 3. Local “pipeline” script

A simple script on your machine that does the same steps:

```bash
#!/bin/bash
set -e
pip install -r requirements.txt
python scripts/build_zip.py    # builds ARM64-compatible zip if needed
aws s3 cp deploy.zip s3://YOUR_BUCKET/PREFIX/deploy.zip
python scripts/deploy_with_boto3.py  # update runtime
```

Run it before pushing or on a schedule. Good for learning; for teams, use GitHub Actions or CodePipeline.

---

## Building an ARM64-compatible ZIP (direct deploy)

AgentCore Runtime runs on **ARM64**. If your dependencies have C extensions (e.g. numpy, cryptography), the ZIP must contain ARM64 wheels.

Options:

1. **Use the AgentCore starter toolkit** in CI (`agentcore launch` or `agentcore deploy`) so it builds the package for you.
2. **Use `uv`** with target platform (see AWS docs):
   ```bash
   uv pip install --python-platform aarch64-manylinux2014 --target pkg -r requirements.txt
   ```
   Then zip `pkg/` + your `src/`.
3. **Use an ARM64 runner** (e.g. GitHub’s `ubuntu-22.04-arm`) and run a normal `pip install -t pkg` there, then zip.

---

## Documents and runbooks

Keep these in your repo (e.g. in `docs/`):

- **Runbook:** “How to deploy the agent” – exact commands for manual deploy and rollback.
- **Architecture:** One-pager: “User → API → AgentCore → our code → Bedrock.”
- **Incidents:** How to check CloudWatch Logs for the runtime, how to revert to a previous S3 version of the ZIP.

Example runbook section:

```markdown
## Deploy
1. Ensure AWS_PROFILE or env is set.
2. Run: agentcore launch  (or: python scripts/deploy_with_boto3.py)
3. Verify: agentcore invoke '{"prompt":"test"}'

## Rollback
1. In AgentCore console, select previous runtime version and set as active.
   Or re-upload previous deploy.zip to S3 and update runtime to point to it.
```

---

## Summary

| Goal              | Approach                                      |
|-------------------|-----------------------------------------------|
| Automate deploy   | GitHub Actions or CodePipeline + CodeBuild   |
| Build ZIP         | Starter toolkit in CI, or uv/ARM64 runner    |
| No manual steps   | Store AWS credentials in secrets; pipeline runs on push |
| Docs              | Runbook + architecture doc in `docs/`         |

Next: [05-advanced-topics.md](05-advanced-topics.md) — observability, Gateway, Memory, and more.
