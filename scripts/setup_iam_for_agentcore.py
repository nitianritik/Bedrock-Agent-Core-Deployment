#!/usr/bin/env python3
"""
Sandbox setup: create execution role and attach Bedrock AgentCore permissions to current user.
Run once so deploy_with_boto3.py can create the agent runtime.
"""
import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
_env_file = PROJECT_ROOT / ".env"
if _env_file.exists():
    for line in _env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            os.environ.setdefault(k.strip(), v.strip())

import boto3

REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
ACCOUNT_ID = boto3.client("sts", region_name=REGION).get_caller_identity()["Account"]
USER_ARN = boto3.client("sts", region_name=REGION).get_caller_identity()["Arn"]
# arn:aws:iam::123:user/cloud_user -> cloud_user
USER_NAME = USER_ARN.split("/")[-1] if "/" in USER_ARN else None

ROLE_NAME = f"AmazonBedrockAgentCoreSDKRuntime-{REGION}"

TRUST_POLICY = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "AssumeRolePolicy",
            "Effect": "Allow",
            "Principal": {"Service": "bedrock-agentcore.amazonaws.com"},
            "Action": "sts:AssumeRole",
            "Condition": {
                "StringEquals": {"aws:SourceAccount": ACCOUNT_ID},
                "ArnLike": {"aws:SourceArn": f"arn:aws:bedrock-agentcore:{REGION}:{ACCOUNT_ID}:*"},
            },
        }
    ],
}

EXECUTION_POLICY = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": ["logs:DescribeLogStreams", "logs:CreateLogGroup"],
            "Resource": [f"arn:aws:logs:{REGION}:{ACCOUNT_ID}:log-group:/aws/bedrock-agentcore/runtimes/*"],
        },
        {"Effect": "Allow", "Action": ["logs:DescribeLogGroups"], "Resource": [f"arn:aws:logs:{REGION}:{ACCOUNT_ID}:log-group:*"]},
        {
            "Effect": "Allow",
            "Action": ["logs:CreateLogStream", "logs:PutLogEvents"],
            "Resource": [f"arn:aws:logs:{REGION}:{ACCOUNT_ID}:log-group:/aws/bedrock-agentcore/runtimes/*:log-stream:*"],
        },
        {"Effect": "Allow", "Action": ["xray:PutTraceSegments", "xray:PutTelemetryRecords", "xray:GetSamplingRules", "xray:GetSamplingTargets"], "Resource": ["*"]},
        {
            "Effect": "Allow",
            "Resource": "*",
            "Action": "cloudwatch:PutMetricData",
            "Condition": {"StringEquals": {"cloudwatch:namespace": "bedrock-agentcore"}},
        },
        {
            "Sid": "BedrockModelInvocation",
            "Effect": "Allow",
            "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
            "Resource": ["arn:aws:bedrock:*::foundation-model/*", f"arn:aws:bedrock:{REGION}:{ACCOUNT_ID}:*"],
        },
    ],
}

# Inline policy for current user to allow AgentCore control-plane actions
AGENTCORE_USER_POLICY = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock-agentcore:CreateAgentRuntime",
                "bedrock-agentcore:UpdateAgentRuntime",
                "bedrock-agentcore:GetAgentRuntime",
                "bedrock-agentcore:ListAgentRuntimes",
                "bedrock-agentcore:DeleteAgentRuntime",
                "bedrock-agentcore:GetAgentRuntimeEndpoint",
            ],
            "Resource": "*",
        },
        {
            "Effect": "Allow",
            "Action": "iam:PassRole",
            "Resource": [f"arn:aws:iam::{ACCOUNT_ID}:role/AmazonBedrockAgentCore*"],
        },
    ],
}


def main():
    iam = boto3.client("iam")
    print("Creating execution role", ROLE_NAME, "...")
    try:
        iam.create_role(
            RoleName=ROLE_NAME,
            AssumeRolePolicyDocument=json.dumps(TRUST_POLICY),
            Description="Execution role for Bedrock AgentCore Runtime (direct deploy)",
        )
        print("  Role created.")
    except iam.exceptions.EntityAlreadyExistsException:
        print("  Role already exists.")

    try:
        iam.put_role_policy(
            RoleName=ROLE_NAME,
            PolicyName="AgentCoreRuntimeExecutionPolicy",
            PolicyDocument=json.dumps(EXECUTION_POLICY),
        )
        print("  Execution policy attached.")
    except Exception as e:
        print("  PutRolePolicy:", e)

    if USER_NAME:
        print("Attaching AgentCore permissions to user", USER_NAME, "...")
        try:
            iam.put_user_policy(
                UserName=USER_NAME,
                PolicyName="BedrockAgentCoreDeployPolicy",
                PolicyDocument=json.dumps(AGENTCORE_USER_POLICY),
            )
            print("  Inline policy attached.")
        except Exception as e:
            print("  PutUserPolicy:", e, "- you may need an admin to attach BedrockAgentCoreFullAccess to your user.")
    else:
        print("Could not determine IAM user name from ARN; skipping user policy. Attach BedrockAgentCoreFullAccess manually.")

    print("Done. Run: python scripts/deploy_with_boto3.py")


if __name__ == "__main__":
    main()
