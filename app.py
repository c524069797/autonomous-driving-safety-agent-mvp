import math
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from store import init_db, save_run


SCENARIOS = {
    "pedestrian": {"name": "行人横穿", "description": "城市道路前方出现横穿行人。", "distance_m": 34.0, "closing_factor": 1.0, "risk": "high"},
    "cut_in": {"name": "邻车加塞", "description": "相邻车道车辆进入本车道。", "distance_m": 28.0, "closing_factor": 0.65, "risk": "medium"},
    "stalled_vehicle": {"name": "前车静止", "description": "快速路前方车辆静止。", "distance_m": 48.0, "closing_factor": 1.0, "risk": "high"},
}


class SimulateRequest(BaseModel):
    scenario_id: str
    speed_kph: int = Field(default=42, ge=10, le=120)
    weather: Literal["clear", "rain"] = "clear"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="Autonomous Driving Safety Agent MVP", version="0.1.0", lifespan=lifespan)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "local"}


@app.get("/api/scenarios")
def scenarios() -> list[dict[str, Any]]:
    return [{"id": key, **value} for key, value in SCENARIOS.items()]


@app.post("/api/simulate")
def simulate(request: SimulateRequest) -> dict[str, Any]:
    if request.scenario_id not in SCENARIOS:
        raise HTTPException(status_code=422, detail="Unknown driving scenario")
    scenario = SCENARIOS[request.scenario_id]
    speed_mps = request.speed_kph / 3.6
    distance = scenario["distance_m"]
    wet_factor = 1.22 if request.weather == "rain" else 1.0
    timeline = []
    min_ttc = math.inf
    interventions = 0
    for step in range(8):
        ttc = distance / max(speed_mps * scenario["closing_factor"], 0.1)
        min_ttc = min(min_ttc, ttc)
        if ttc < 1.8:
            decision, acceleration, safety = "紧急制动", -7.0 / wet_factor, "intervene"
            interventions += 1
        elif ttc < 3.8:
            decision, acceleration, safety = "受控制动", -3.2 / wet_factor, "guarded"
        elif request.scenario_id == "stalled_vehicle" and step < 2:
            decision, acceleration, safety = "评估左侧变道", -1.0, "monitoring"
        else:
            decision, acceleration, safety = "保持车道并监测", 0.0, "normal"
        timeline.append({"time_s": round(step * 0.5, 1), "distance_m": round(max(distance, 0), 1), "speed_kph": round(speed_mps * 3.6, 1), "ttc_s": round(ttc, 2), "decision": decision, "safety_state": safety})
        speed_mps = max(0.0, speed_mps + acceleration * 0.5)
        distance = max(0.0, distance - speed_mps * scenario["closing_factor"] * 0.5)
    final_speed = round(speed_mps * 3.6, 1)
    safe = final_speed < 5 or min_ttc >= 2.0
    result = {
        "observation": {"scenario_id": request.scenario_id, "scenario": scenario, "initial_speed_kph": request.speed_kph, "weather": request.weather, "timeline": timeline},
        "decision": {"risk_level": scenario["risk"], "policy": "TTC 分级决策 + 独立安全监护器", "minimum_ttc_s": round(min_ttc, 2)},
        "action": {"final_speed_kph": final_speed, "result": "安全降级完成" if safe else "需要人工接管", "safety_interventions": interventions},
        "metrics": {"frames": len(timeline), "minimum_ttc_s": round(min_ttc, 2), "final_speed_kph": final_speed, "safe": safe},
    }
    return {"run_id": save_run(f"{scenario['name']}：{result['action']['result']}", result), **result}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(Path(__file__).parent / "web" / "index.html")


app.mount("/static", StaticFiles(directory=Path(__file__).parent / "web"), name="static")
