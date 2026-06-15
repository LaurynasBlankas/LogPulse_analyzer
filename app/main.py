import asyncio
import time
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel

from app.services.ai_client import analyze_log_error_async
from app.services.notifier import send_discord_alert

app = FastAPI(title="LogPulse: Async Log & Alert Analyzer")


class LogPayload(BaseModel):
    service_name: str
    severity: str
    error_message: str


async def get_system_health_status() -> dict:
    await asyncio.sleep(0.5)
    return {"cpu_utilization": "88%", "active_incidents": 2, "status": "DEGRADED"}

@app.post("/api/v1/logs")
async def process_log(log: LogPayload, background_tasks: BackgroundTasks):
    if log.severity.upper() not in ["ERROR", "CRITICAL"]:
        return {"status": "ignored", "message": "Severity does not require AI diagnostics."}

    start_time = time.perf_counter()

    ai_task = asyncio.create_task(analyze_log_error_async(log.error_message, log.service_name))
    health_task = asyncio.create_task(get_system_health_status())

    results = await asyncio.gather(ai_task, health_task, return_exceptions=True)

    ai_result = results[0]
    system_health = results[1]

    if isinstance(ai_result, Exception):
        print(f"Downstream AI service failed: {ai_result}")
        ai_analysis = "AI Diagnostics temporarily unavailable due to high upstream demand. Please retry later."
        should_alert = False
    else:
        ai_analysis = ai_result
        should_alert = True

    if isinstance(system_health, Exception):
        system_health = {"status": "UNKNOWN", "error": "Health check service failed"}

    if should_alert:
        background_tasks.add_task(send_discord_alert, log.service_name, ai_analysis)

    duration = time.perf_counter() - start_time

    return {
        "status": "partial_success" if isinstance(ai_result, Exception) else "success",
        "processing_time_seconds": f"{duration:.4f}",
        "system_health_snapshot": system_health,
        "ai_diagnostics": ai_analysis
    }