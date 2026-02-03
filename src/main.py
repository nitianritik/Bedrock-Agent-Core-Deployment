"""
Bedrock AgentCore entrypoint: simple agent that responds to prompts.

This module implements the AgentCore contract:
- POST /invocations -> handled by @app.entrypoint
- GET /ping -> provided by the SDK

Run locally: python -m src.main
Deploy: use agentcore launch (or scripts/deploy_with_boto3.py)
"""

from bedrock_agentcore import BedrockAgentCoreApp

app = BedrockAgentCoreApp()


@app.entrypoint
def my_agent(payload: dict) -> dict:
    """
    Main agent logic. Called for each POST /invocations request.

    Args:
        payload: JSON body, e.g. {"prompt": "Hello!"} or {"message": "..."}

    Returns:
        Dict with at least "result" for the response text.
    """
    prompt = payload.get("prompt") or payload.get("message") or ""
    if not prompt.strip():
        return {"result": "Send a 'prompt' or 'message' in the JSON body and I'll respond."}

    # Simple echo-style response for demo. Replace with Bedrock InvokeModel
    # when you add boto3 and bedrock-runtime (see requirements.txt and docs).
    reply = f"You said: {prompt}. (Replace this with a real Bedrock call; see docs.)"
    return {"result": reply}


if __name__ == "__main__":
    # Local development: serve on port 8080
    app.run(host="0.0.0.0", port=8080)
