import os
import time
from fastapi import FastAPI, Header, HTTPException, Depends
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from schemas import AgentDecision, AgentRequest, AgentResponse
from tools import TOOLS

app = FastAPI(title="Pump Maintenance Agent API")

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
APP_API_KEY = os.environ.get("APP_API_KEY", "dev-secret-key")

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != APP_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid X-API-Key header")

def gemini_brain(memory: list[str]) -> AgentDecision:
    prompt = f"""
    You are an automated industrial maintenance assistant.
    Review the history and decide the very next step.
    
    Available Tools:
    - find_unhealthy_pumps(): Scans all pumps and returns any with 'warning' or 'degraded' status.
    - check_pump_status(pump_id): Checks one specific pump.
    - schedule_maintenance(pump_id): Books a repair ticket for a pump.
    
    History:
    {chr(10).join(memory)}
    """
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=AgentDecision,
                    temperature=0.0
                ),
            )
            return AgentDecision.model_validate_json(response.text)
        except ServerError:
            if attempt == 2:
                raise HTTPException(status_code=503, detail="Gemini model temporarily unavailable.")
            time.sleep(2)

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/agent/run", response_model=AgentResponse, dependencies=[Depends(verify_api_key)])
def execute_agent(request: AgentRequest):
    memory = [f"User Goal: {request.goal}"]
    steps = 0

    while steps < request.max_steps:
        steps += 1
        decision = gemini_brain(memory)

        if decision.action == "final_answer":
            return AgentResponse(
                goal=request.goal,
                final_answer=decision.answer or "Task completed.",
                steps_taken=steps,
                execution_trace=memory
            )

        elif decision.action == "use_tool" and decision.tool_name:
            try:
                tool_fn = TOOLS[decision.tool_name]
                result = tool_fn(decision.tool_input or "")
            except Exception as e:
                result = f"Tool error: {str(e)}"

            memory.append(f"Step {steps}: {decision.tool_name}('{decision.tool_input or ''}') -> {result}")

    return AgentResponse(
        goal=request.goal,
        final_answer="Stopped: Reached maximum step limit.",
        steps_taken=steps,
        execution_trace=memory
    )
