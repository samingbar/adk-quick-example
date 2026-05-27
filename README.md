# ADK + Temporal Agentic Loop Example

This repo is a runnable ADK version of Temporal's Claude tool-calling cookbook pattern. Instead of hand-writing the agent loop and Claude tool schema, ADK owns the loop and tool calling. Temporal owns durable execution:

- `TemporalModel` runs each model invocation as a Temporal Activity.
- `activity_tool` exposes each ADK tool as a Temporal Activity with retries and timeouts.
- The Workflow hosts the ADK `InMemoryRunner`, so a crashed worker can resume from Temporal history.
- The same code can connect to a local Temporal dev server or Temporal Cloud.

Sources used while building this example:

- Temporal cookbook: https://docs.temporal.io/ai-cookbook/agentic-loop-tool-call-claude-python
- ADK Temporal integration: https://adk.dev/integrations/temporal/

## What This Demonstrates

The sample agent is a small retail support agent with durable tools:

- `lookup_order`
- `check_inventory`
- `create_return_authorization`
- `escalate_to_human`

Ask questions such as:

```bash
uv run adk-temporal-start "Can customer C-100 return order A1001 because it arrived damaged?"
uv run adk-temporal-start "Is SKU TRAVEL-MUG-16 available and what happened to order A1002?"
```

The model decides which tools to call. In Temporal UI you should see model calls and tool calls as Activities.

## Install

```bash
uv sync
cp .env.example .env
```

The default `demo-support` model is deterministic and does not require external model credentials. To use a real Gemini model, set `GOOGLE_API_KEY` and `ADK_MODEL=gemini-flash-latest` in `.env`.

## Run Locally

Start Temporal:

```bash
temporal server start-dev
```

In another terminal, start the worker:

```bash
uv run adk-temporal-worker
```

In a third terminal, start a Workflow:

```bash
uv run adk-temporal-start "Can customer C-100 return order A1001 because it arrived damaged?"
```

## Run Against Temporal Cloud

Set these values in `.env`:

```bash
TEMPORAL_ADDRESS=<namespace>.<account>.tmprl.cloud:7233
TEMPORAL_NAMESPACE=<namespace>.<account>
TEMPORAL_API_KEY=<your-temporal-cloud-api-key>
TEMPORAL_TLS=true
TEMPORAL_TASK_QUEUE=adk-temporal-agent-task-queue
```

Then run the same worker and start commands:

```bash
uv run adk-temporal-worker
uv run adk-temporal-start "Check order A1003 and escalate if it needs a human."
```

## How This Maps To The Temporal Cookbook

The cookbook's core loop explicitly builds Claude messages, calls Claude in an Activity, detects tool-use blocks, executes dynamic tool Activities, appends tool results, and repeats.

In this ADK version:

- ADK's `Agent` handles the repeated model/tool loop.
- ADK generates tool declarations from Python signatures and docstrings.
- `TemporalModel` moves model invocations into Temporal Activities.
- `activity_tool` moves tool invocations into Temporal Activities.
- `GoogleAdkPlugin` configures the worker/client for ADK serialization and deterministic Workflow execution.

## Model Note

The original cookbook uses Claude directly. ADK Python can use several model backends, and the Temporal integration's `TemporalModel` takes a model name resolved by ADK's model registry. This sample defaults to a tiny deterministic `demo-support` model so a local Temporal smoke test works without external credentials. For a real hosted model, set `ADK_MODEL=gemini-flash-latest` with `GOOGLE_API_KEY`, or configure another ADK-supported model backend. The durable ADK/Temporal architecture is the same: model calls and tools are Activities, while the agent loop runs in the Workflow.

## Project Layout

```text
src/adk_temporal_agent/
  activities.py        # Durable business tools
  agent.py             # ADK agent + Temporal Workflow
  demo_model.py        # Deterministic ADK model for local smoke tests
  temporal_client.py   # Local/Cloud Temporal client config
  worker.py            # Worker process
  start_workflow.py    # CLI client to execute the Workflow
tests/
  test_activities.py
  test_agent_contract.py
  test_settings.py
```
