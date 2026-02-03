# IAM Permissions for Deploying to AgentCore

When you run the deploy script, it needs these AWS permissions.

---

## What was done (sandbox)

1. **Execution role** – `AmazonBedrockAgentCoreSDKRuntime-us-east-1` was created with the correct trust policy and execution policy (logs, X-Ray, CloudWatch, Bedrock). Created by `scripts/setup_iam_for_agentcore.py`.
2. **S3** – Bucket and deployment zip are in place.
3. **CreateAgentRuntime** – Still blocked: *no service control policy allows the bedrock-agentcore:CreateAgentRuntime action*.

So the **Organization’s Service Control Policy (SCP)** is blocking Bedrock AgentCore control-plane actions in this account. IAM user policies cannot override an SCP deny.

---

## If you're in an AWS Organization (sandbox / SCP)

The error *"no service control policy allows the bedrock-agentcore:CreateAgentRuntime action"* means:

- Your account (510429349726) is in an Organization (management account 674998908974).
- An **SCP** is either denying `bedrock-agentcore:*` or not explicitly allowing it.
- SCPs are set by **org admins** in the management account; you cannot change them from this account.

**What an org admin must do:**

1. In **AWS Organizations** (management account 674998908974) → **Policies** → open the SCP that applies to this account (e.g. `p-iq8d93ev`).
2. Either:
   - **Allow** Bedrock AgentCore: add a statement that allows `bedrock-agentcore:*` (or at least `CreateAgentRuntime`, `UpdateAgentRuntime`, `GetAgentRuntime`, `ListAgentRuntimes`) on the relevant resources, or
   - **Exclude** this account or OU from the SCP that denies these actions.

After the SCP allows Bedrock AgentCore, run again:

```bash
source .venv/bin/activate
python scripts/deploy_with_boto3.py
```

The execution role and S3 setup are already in place.

---

## Fix: Add permissions for your IAM user (non-org or after SCP is fixed)

Attach a policy that allows AgentCore control-plane actions to the IAM user you use (e.g. `cloud_user`).

### Option A: Use the AWS managed policy (quick)

1. In **IAM** → **Users** → select your user (e.g. `cloud_user`).
2. **Add permissions** → **Attach policies directly**.
3. Search for **BedrockAgentCoreFullAccess** (or similar Bedrock AgentCore managed policy) and attach it.

Names may vary by region; check [IAM permissions for AgentCore Runtime](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html).

### Option B: Custom policy (least privilege)

Create a custom policy that allows at least:

- `bedrock-agentcore:CreateAgentRuntime`
- `bedrock-agentcore:UpdateAgentRuntime`
- `bedrock-agentcore:GetAgentRuntime`
- `bedrock-agentcore:DeleteAgentRuntime` (optional, for cleanup)
- `iam:PassRole` for the execution role (e.g. `AmazonBedrockAgentCoreSDKRuntime-*`)

Plus any S3 permissions you already have (bucket create, PutObject, GetObject).

---

## Execution role for the runtime

The script uses the role:

`arn:aws:iam::{account_id}:role/AmazonBedrockAgentCoreSDKRuntime-{region}`

That role must exist in your account and be allowed to run the runtime (Bedrock AgentCore execution role). If it doesn’t exist, create it using the [AgentCore Runtime permissions](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html) guide.

---

## After adding permissions

Run deploy again (your `.env` already has credentials; S3 bucket and zip are in place):

```bash
source .venv/bin/activate
python scripts/deploy_with_boto3.py
```

If you already created a runtime and only need to update it, set `AGENTCORE_RUNTIME_ID` in `.env` to the runtime ID and run the script again.
