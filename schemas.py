from typing import Literal, Optional
from pydantic import BaseModel, Field

class AgentDecision(BaseModel):
    thought: str
    action: Literal["use_tool", "final_answer"]
    tool_name: Optional[Literal[
        "check_pump_status", 
        "find_unhealthy_pumps", 
        "schedule_maintenance"
    ]] = None
    tool_input: Optional[str] = None
    answer: Optional[str] = None

class AgentRequest(BaseModel):
    goal: str = Field(example="Find any unhealthy pumps and schedule maintenance for them.")
    max_steps: int = Field(default=6, ge=1, le=10)

class AgentResponse(BaseModel):
    goal: str
    final_answer: str
    steps_taken: int
    execution_trace: list[str]
