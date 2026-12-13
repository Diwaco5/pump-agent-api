# Autonomous Pump Maintenance Agent API

An autonomous, production-deployed industrial diagnostics agent built with FastAPI, Pydantic, Gemini 3.5 Flash, and Scikit-Learn, hosted on Google Cloud Run.
Instead of a single prompt-response wrapper, this service operates as a typed state-machine loop that inspects industrial pump telemetry (vibration_mm_s, temperature_f, pressure_psi, flow_rate_gpm), runs predictive failure inference using a trained .joblib model stored in Google Cloud Storage, and autonomously schedules maintenance tickets.

## Live Endpoints
* **Service Root:** https://pump-agent-api-293895080530.us-central1.run.app/
* **Interactive Docs:** https://pump-agent-api-293895080530.us-central1.run.app/docs
* **Health Check:** https://pump-agent-api-293895080530.us-central1.run.app/health

## Architecture Overview
```mermaid
flowchart LR
    flowchart TD
    User([Client / Operator Request]) -->|POST /agent/run + X-API-Key| API[FastAPI Orchestrator]
    API --> Loop{Agent Control Loop<br/>max_steps Guardrail}
    Loop -->|Current Memory State| LLM[Gemini 3.5 Flash<br/>Pydantic Structured Output]
    LLM -->|AgentDecision: use_tool| Router[Tool Registry]
    
    Router --> T1[find_unhealthy_pumps<br/>Pandas Telemetry Scan]
    Router --> T2[check_pump_status<br/>Sensor Lookup]
    Router --> T3[predict_pump_failure<br/>Scikit-Learn .joblib via GCS]
    Router --> T4[schedule_maintenance<br/>Ticket Automation]
    
    T1 & T2 & T3 & T4 -->|Observation / Error Handling| Loop
    LLM -->|AgentDecision: final_answer| Resp([AgentResponse + Execution Trace])

```
pump_agent_api/
├── main.py                # FastAPI endpoints, auth middleware, and Gemini control loop
├── schemas.py             # Pydantic models for LLM decisions and API contracts
├── tools.py               # Pandas telemetry queries, GCS ML model loader, and actions
├── pump_telemetry.csv     # Industrial pump sensor dataset
├── requirements.txt       # Python dependencies
└── Dockerfile             # Slim Python 3.11 container configuration for Cloud Run


## Key Features
* **Typed State Machine:** Enforces structured tool calls via Pydantic schemas (`AgentDecision`).
* **ML Inference Integration:** Loads `model.joblib` from Google Cloud Storage (`gs://pump-agent-api-models/model.joblib`), aligns features automatically via `feature_names_in_`, and caches artifacts in `/tmp`.
* **Resilient Guardrails:** Includes `max_steps` bounds, `try/except` tool error feedback, and `X-API-Key` authentication.
