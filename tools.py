import pandas as pd

CSV_PATH = "pump_telemetry.csv"

def check_pump_status(pump_id: str) -> str:
    """Reads pump_telemetry.csv for a specific pump."""
    df = pd.read_csv(CSV_PATH)
    row = df[df["pump_id"] == pump_id]
    if row.empty:
        return f"Error: {pump_id} not found."
    r = row.iloc[0]
    return f"Pump {pump_id} | Status: {r['status']} | Vibration: {r['vibration_mm_s']} mm/s | Temp: {r['temperature_c']}°C"

def find_unhealthy_pumps(_: str = "") -> str:
    """Scans the entire CSV and returns all pumps not in 'normal' status."""
    df = pd.read_csv(CSV_PATH)
    unhealthy = df[df["status"] != "normal"]
    if unhealthy.empty:
        return "All pumps are operating normally."
    return str(unhealthy.to_dict(orient="records"))

def schedule_maintenance(pump_id: str) -> str:
    """Creates a repair ticket for a specific pump."""
    return f"Success: Maintenance ticket created for {pump_id}."

TOOLS = {
    "check_pump_status": check_pump_status,
    "find_unhealthy_pumps": find_unhealthy_pumps,
    "schedule_maintenance": schedule_maintenance
}
