#!/usr/bin/env python3
"""
Deploy the agent to Bedrock AgentCore using boto3 (no CLI).

Prerequisites:
- AWS credentials in env (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY) or aws configure
- S3 bucket created (see .env.example for AGENTCORE_S3_BUCKET)
- IAM permissions: s3:PutObject, bedrock-agentcore-control:CreateAgentRuntime/UpdateAgentRuntime,
  and the execution role used by the runtime (e.g. AmazonBedrockAgentCoreSDKRuntime-<region>)

Usage:
  export $(grep -v '^#' .env | xargs)   # load .env
  python scripts/deploy_with_boto3.py

Optional env:
  AGENTCORE_S3_BUCKET   - S3 bucket for deployment zip
  AGENTCORE_S3_PREFIX   - S3 key prefix (default: agent-name)
  AGENTCORE_AGENT_NAME  - Agent runtime name (default: bedrock-agentcore-demo)
  AGENTCORE_RUNTIME_ID  - If set, update existing runtime; else create new
  AWS_DEFAULT_REGION    - Region (e.g. us-east-1)
"""

import os
import sys
import zipfile
from pathlib import Path

# Project root = parent of scripts/
PROJECT_ROOT = Path(__file__).resolve().parent.parent
# Load .env from project root if present (no extra deps: manual parse)
_env_file = PROJECT_ROOT / ".env"
if _env_file.exists():
    for line in _env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip())

try:
    import boto3
except ImportError:
    print("Install boto3: pip install boto3", file=sys.stderr)
    sys.exit(1)
SRC_DIR = PROJECT_ROOT / "src"
REQUIREMENTS = PROJECT_ROOT / "requirements.txt"
ZIP_NAME = "deploy.zip"


def get_env(key: str, default: str = "") -> str:
    return os.environ.get(key, default).strip()


def build_zip() -> Path:
    """Create a deployment zip: src/ + installed deps in a flat structure (simplified)."""
    zip_path = PROJECT_ROOT / ZIP_NAME
    # For a minimal demo we zip only src. For real deploy use agentcore CLI or
    # uv pip install --target pkg -r requirements.txt then zip pkg + src.
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in SRC_DIR.rglob("*"):
            if f.is_file() and "__pycache__" not in str(f):
                arcname = f.relative_to(PROJECT_ROOT)
                zf.write(f, arcname)
    print(f"Built {zip_path}")
    return zip_path


def main() -> None:
    region = get_env("AWS_DEFAULT_REGION") or "us-east-1"
    bucket = get_env("AGENTCORE_S3_BUCKET")
    prefix = get_env("AGENTCORE_S3_PREFIX") or get_env("AGENTCORE_AGENT_NAME") or "bedrock-agentcore-demo"
    agent_name = get_env("AGENTCORE_AGENT_NAME") or "bedrock-agentcore-demo"
    runtime_id = get_env("AGENTCORE_RUNTIME_ID")

    sts = boto3.client("sts", region_name=region)
    try:
        account_id = sts.get_caller_identity()["Account"]
    except Exception as e:
        print("AWS credentials failed. Check AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, and region.", file=sys.stderr)
        print(e, file=sys.stderr)
        sys.exit(1)

    if not bucket:
        bucket = f"bedrock-agentcore-code-{account_id}-{region}"
        print(f"No AGENTCORE_S3_BUCKET set; using {bucket}")

    zip_path = build_zip()
    s3_key = f"{prefix.rstrip('/')}/deployment_package.zip"

    s3 = boto3.client("s3", region_name=region)
    # Create bucket if it doesn't exist (S3 bucket names are global; use region for location)
    try:
        s3.head_bucket(Bucket=bucket)
    except s3.exceptions.ClientError as e:
        if e.response["Error"]["Code"] == "404":
            print(f"Creating bucket s3://{bucket} ...")
            create_kwargs = {"Bucket": bucket}
            if region != "us-east-1":
                create_kwargs["CreateBucketConfiguration"] = {"LocationConstraint": region}
            s3.create_bucket(**create_kwargs)
            print("Bucket created.")
        else:
            raise

    print(f"Uploading to s3://{bucket}/{s3_key} ...")
    s3.upload_file(str(zip_path), bucket, s3_key)
    print("Upload done.")

    role_arn = f"arn:aws:iam::{account_id}:role/AmazonBedrockAgentCoreSDKRuntime-{region}"
    # If this role doesn't exist, create it per AWS docs or use your own role ARN.

    client = boto3.client("bedrock-agentcore-control", region_name=region)
    artifact = {
        "codeConfiguration": {
            "code": {
                "s3": {"bucket": bucket, "prefix": s3_key},
            },
            "runtime": "PYTHON_3_12",
            "entryPoint": ["python", "-m", "src.main"],
        },
    }

    if runtime_id:
        print(f"Updating agent runtime {runtime_id} ...")
        resp = client.update_agent_runtime(
            agentRuntimeId=runtime_id,
            agentRuntimeArtifact=artifact,
            networkConfiguration={"networkMode": "PUBLIC"},
            roleArn=role_arn,
        )
    else:
        print(f"Creating agent runtime '{agent_name}' ...")
        resp = client.create_agent_runtime(
            agentRuntimeName=agent_name,
            agentRuntimeArtifact=artifact,
            networkConfiguration={"networkMode": "PUBLIC"},
            roleArn=role_arn,
        )

    print("Success:", resp.get("agentRuntimeArn", resp.get("status", resp)))
    if not runtime_id and resp.get("agentRuntimeId"):
        print("Set for next update: export AGENTCORE_RUNTIME_ID=", resp["agentRuntimeId"])


if __name__ == "__main__":
    main()
