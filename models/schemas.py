from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):
    mensaje: str = Field(min_length=1, max_length=12000)
    session_id: str = Field(default="web", min_length=1, max_length=120)


class TaskRequest(BaseModel):
    tarea: str = Field(min_length=1, max_length=12000)
    contexto: str | None = Field(default=None, max_length=12000)
    session_id: str = Field(default="web", min_length=1, max_length=120)


class ChatResponse(BaseModel):
    respuesta: str
    categoria: str = "tutor"
    fuentes: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: str
    agente: str
    proveedor: str
    modelo: str


class HallazgoTecnico(BaseModel):
    variable: str = Field(description="Variable o elemento del proceso")
    observacion: str = Field(description="Hallazgo técnico o dato relevante")
    prioridad: str = Field(description="Baja, media o alta")


class ReporteTecnico(BaseModel):
    titulo: str = Field(description="Título del reporte técnico")
    resumen: str = Field(description="Resumen técnico breve")
    hallazgos: list[HallazgoTecnico] = Field(default_factory=list)
    recomendaciones: list[str] = Field(default_factory=list)
    precauciones: list[str] = Field(default_factory=list)
