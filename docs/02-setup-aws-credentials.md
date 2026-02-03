# Setting Up AWS Credentials (Access Key & Secret Key)

**Important:** Never commit your real AWS Access Key or Secret Key into code or Git. Always use environment variables or the AWS config file.

---

## Option 1: Environment variables (good for scripts and CI)

1. **Create a `.env` file** in the project root (this file is gitignored):

   ```bash
   cp .env.example .env
   ```

2. **Edit `.env`** and add your keys:

   ```env
   AWS_ACCESS_KEY_ID=AKIA...
   AWS_SECRET_ACCESS_KEY=your-secret-key
   AWS_DEFAULT_REGION=us-east-1
   ```

3. **Load them in your shell** when working locally:

   ```bash
   export $(grep -v '^#' .env | xargs)
   ```

   Or use a tool like `direnv` so they load automatically when you `cd` into the project.

4. **Verify:**

   ```bash
   aws sts get-caller-identity
   ```

   You should see your account ID and user/role.

---

## Option 2: AWS CLI config file (good for daily use)

1. **Install AWS CLI** (if needed):

   ```bash
   pip install awscli
   # or: brew install awscli
   ```

2. **Configure credentials:**

   ```bash
   aws configure
   ```

   It will ask for:

   - **AWS Access Key ID**
   - **AWS Secret Access Key**
   - **Default region** (e.g. `us-east-1` or `us-west-2`)

   This writes to `~/.aws/credentials` and `~/.aws/config`. These files are not in your project, so they are safe from accidental commit.

3. **Verify:**

   ```bash
   aws sts get-caller-identity
   ```

---

## Regions and Bedrock / AgentCore

- **Bedrock** and **AgentCore** are not available in every region. Use a supported region, e.g.:
  - `us-east-1`
  - `us-west-2`
- Set the same region in your env or `aws configure` so both Bedrock and AgentCore APIs are used in that region.

---

## Permissions your user/role needs

For **Bedrock AgentCore** (create runtime, deploy, invoke) and **Bedrock** (invoke model), your IAM user or role typically needs:

- **AgentCore:** `bedrock-agentcore-control:*`, S3 (read your deployment bucket), CloudWatch Logs.
- **Bedrock:** `bedrock:InvokeModel` (and optionally `bedrock:InvokeModelWithResponseStream`).

AWS documents the full list here: [IAM permissions for AgentCore](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-permissions.html).  
For a quick start, you can use a policy that allows these services in your account (or attach the managed policies AWS suggests for AgentCore).

---

## Summary

| Method              | Where keys live        | Use case                    |
|---------------------|------------------------|-----------------------------|
| `.env` + `export`   | Project `.env` (gitignored) | Local dev, scripts          |
| `aws configure`     | `~/.aws/credentials`   | CLI, SDK, daily development |

Next: [03-quick-start-deploy.md](03-quick-start-deploy.md) — create the agent and deploy it.
