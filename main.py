from pathlib import Path
import os
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

from models.schemas import ChatRequest, ChatResponse, TaskRequest, HealthResponse
from core.agent_service import AgentService

load_dotenv()
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="INSTRUMENTA IA",
    description="Asistente pedagógico para instrumentación industrial y control de procesos.",
    version="1.0.0",
)

agent_service = AgentService()

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
def home():
    index = FRONTEND_DIR / "index.html"
    if not index.exists():
        raise HTTPException(status_code=404, detail="No se encontró el frontend.")
    return FileResponse(index)


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", agente=agent_service.name,
                          proveedor=agent_service.provider, modelo=agent_service.model)


@app.get("/health/detail")
def health_detail():
    return {
        "status": "ok",
        "agente": agent_service.name,
        "proveedor": agent_service.provider,
        "modelo": agent_service.model,
        "especialidad": "Instrumentación industrial y control de procesos",
    }


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = agent_service.chat(request.mensaje, request.session_id)
        return ChatResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No fue posible procesar la consulta: {exc}")


@app.post("/agent", response_model=ChatResponse)
def task(request: TaskRequest):
    try:
        prompt = request.tarea
        if request.contexto:
            prompt = f"Contexto proporcionado:\n{request.contexto}\n\nTarea:\n{request.tarea}"
        result = agent_service.chat(prompt, request.session_id)
        return ChatResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No fue posible ejecutar la tarea: {exc}")


@app.delete("/sessions/{session_id}")
def clear_session(session_id: str):
    removed = agent_service.clear_session(session_id)
    return {"session_id": session_id, "cleared": removed}


@app.get("/tools/scale")
def scale_signal(current_ma: float, minimum: float, maximum: float):
    from core.tools import escalar_corriente
    try:
        value = escalar_corriente.invoke({
            "corriente_ma": current_ma,
            "rango_minimo": minimum,
            "rango_maximo": maximum,
        })
        return {"resultado": value}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))
