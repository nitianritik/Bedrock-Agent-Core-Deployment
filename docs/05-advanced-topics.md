# Advanced Topics: Observability, Gateway, Memory, and More

Once your agent is deployed, you can add observability, secure connections, and memory.

---

## Observability (traces and logs)

**Why:** To debug failures, see latency, and understand what your agent is doing.

- **CloudWatch Logs** – AgentCore can send your agent’s stdout/stderr to a log group. Enable this when you create/update the runtime or via the console.
- **X-Ray / OpenTelemetry** – For distributed traces across Bedrock and your code:
  - Add `aws-opentelemetry-distro` to your dependencies.
  - In your entrypoint, run with `opentelemetry-instrument main.py` (or equivalent) so the runtime starts the app with tracing.
- **AgentCore console** – Use “Observability” or “Transaction search” (when enabled) to see invocations and correlate with logs.

**Quick win:** Turn on CloudWatch Logs for the runtime and add structured logs in your agent (e.g. `print(json.dumps({"event": "invocation", "prompt_len": len(payload)}))`).

---

## Gateway (secure connections to tools and APIs)

**Gateway** lets your agent call internal APIs or tools without putting secrets in the agent code. You register endpoints and credentials in AgentCore; the runtime injects or resolves them when your agent runs.

- **Use case:** Call internal REST APIs, databases, or third-party APIs using IAM or stored secrets.
- **Docs:** [Securely connect tools and resources via Gateway](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/gateway.html).

---

## Memory (conversation and state)

**Memory** gives your agent access to persistent or session-scoped state (e.g. conversation history, user preferences).

- **Use case:** Multi-turn conversations, personalization, or storing results between invocations.
- **Docs:** [Add memory to your agent](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/memory.html).

You’ll use the AgentCore APIs or SDK to read/write memory from inside your `@app.entrypoint` logic.

---

## WebSocket (streaming)

For streaming responses (token-by-token or chunk-by-chunk), AgentCore supports a **WebSocket** endpoint (e.g. `/ws`). The Python SDK may expose this via a decorator (e.g. `@app.websocket`).

- **Use case:** Chat UIs that show the model’s answer as it’s generated.
- **Docs:** [Get started with bidirectional streaming using WebSocket](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-get-started-websocket.html).

---

## Multiple frameworks (Strands, LangGraph, etc.)

The AgentCore **runtime** is framework-agnostic: it only needs HTTP `/invocations` (and optionally `/ping`, `/ws`). You can implement the handler with:

- **Strands Agents**
- **LangGraph**
- **OpenAI / Google / other SDKs**

So your “agent” can be a Strands app, a LangGraph graph, or a custom loop that calls Bedrock. You still expose one entrypoint (e.g. `main.py` with `@app.entrypoint`) that receives the payload and returns the response. The “Create agent” flow (`agentcore create`) can scaffold projects for different frameworks.

---

## Direct deploy vs container

| Aspect            | Direct (ZIP)     | Container (ECR)   |
|-------------------|------------------|-------------------|
| Package size      | ≤ 250 MB zipped  | Up to ~1 GB       |
| Build             | ZIP + deps       | Dockerfile, ECR   |
| Iteration speed   | Fast             | Slower            |
| Session creation  | Higher (e.g. 25/s) | Lower           |
| Use when          | Small deps, fast iteration | Large deps, custom OS |

---

## Creating documents and runbooks

- **Architecture diagram** – User → API Gateway / direct → AgentCore → your code → Bedrock. Draw in Mermaid or a doc.
- **Runbook** – Deploy, rollback, how to read logs, how to revert to a previous version.
- **API contract** – JSON schema for `POST /invocations` request and response so frontend or API consumers know what to send and expect.
- **Changelog** – Keep a `CHANGELOG.md` or release notes for each deploy so you know what changed when.

---

## Security checklist

- Never commit AWS keys or secrets; use env vars or AWS config.
- Use IAM roles with least privilege (only the permissions AgentCore and Bedrock need).
- If the agent calls external APIs, use Gateway or secret managers instead of hardcoding.
- Enable logging and monitoring so you can detect misuse or errors.

---

## Where to go next

- [AgentCore Developer Guide](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/)
- [Bedrock AgentCore samples (GitHub)](https://github.com/awslabs/amazon-bedrock-agentcore-samples/)
- [Bedrock AgentCore starter toolkit (GitHub)](https://github.com/aws/bedrock-agentcore-starter-toolkit)

You now have a path from basics (what is AgentCore, credentials, deploy) to pipelines and advanced features. Use the README in the repo as your index and follow the doc links as you go.
