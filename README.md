# Autonomous Pump Maintenance Agent API

Production-deployed industrial diagnostics agent built with **FastAPI**, **Pydantic**, **Gemini 3.5 Flash**, and **Scikit-Learn** on **Google Cloud Run**.

## Live Endpoints
* **Service Root:** https://pump-agent-api-293895080530.us-central1.run.app/
* **Interactive Docs:** https://pump-agent-api-293895080530.us-central1.run.app/docs
* **Health Check:** https://pump-agent-api-293895080530.us-central1.run.app/health

## Architecture Overview
```mermaid
flowchart LR
    Client --> FastAPI --> Loop[Agent State Loop]
    Loop <--> Gemini[Gemini 3.5 Flash + Pydantic]
    Loop <--> Tools[Pandas CSV + GCS .joblib ML Model + Maintenance Ticket]
```

## Key Features
* **Typed State Machine:** Enforces structured tool calls via Pydantic schemas (`AgentDecision`).
* **ML Inference Integration:** Loads `model.joblib` from Google Cloud Storage (`gs://pump-agent-api-models/model.joblib`), aligns features automatically via `feature_names_in_`, and caches artifacts in `/tmp`.
* **Resilient Guardrails:** Includes `max_steps` bounds, `try/except` tool error feedback, and `X-API-Key` authentication.
