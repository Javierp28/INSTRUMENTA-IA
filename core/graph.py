"""Grafo coordinador LangGraph con rutas de tutoría, cálculo, RAG, análisis y reporte."""
import os
from typing import TypedDict, Literal, Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain.agents import create_agent
from langgraph.graph import StateGraph, START, END

from core.llm_factory import crear_llm
from core.tools import TOOLS_BASE
from core.rag import obtener_motor
from models.schemas import ReporteTecnico

AGENT_NAME = os.getenv("AGENT_NAME", "INSTRUMENTA IA")
ROLE = os.getenv("AGENT_ROLE", "asistente pedagógico de instrumentación industrial y control de procesos")


class AgentState(TypedDict, total=False):
    question: str
    history: list
    route: str
    answer: str
    sources: list[str]
    research: str
    analysis: str
    structured_report: Any


def _text(content):
    if isinstance(content, str):
        return content
    return str(content)


def _heuristic_route(question: str) -> str:
    q = question.lower()
    if any(x in q for x in ["manual", "ficha técnica", "procedimiento", "documento", "norma", "según el pdf"]):
        return "documentos"
    if any(x in q for x in ["reporte", "informe técnico", "informe de laboratorio"]):
        return "reporte"
    if any(x in q for x in ["analiza", "diagnostica", "causa raíz", "investiga", "evalúa una falla"]):
        return "analisis"
    if any(x in q for x in ["ma", "4-20", "4 a 20", "escalar", "convierte", "calcula", "psi", "bar", "kpa"]):
        return "calculo"
    return "tutor"


def coordinator(state: AgentState) -> dict:
    question = state["question"]
    try:
        prompt = (
            "Clasifica la consulta en una sola categoría: tutor, calculo, documentos, analisis o reporte.\n"
            "calculo: operaciones, escalamiento, señales, unidades.\n"
            "documentos: preguntas que requieren buscar manuales o archivos cargados.\n"
            "analisis: diagnóstico, investigación o evaluación técnica de un caso.\n"
            "reporte: solicitud explícita de informe estructurado.\n"
            "tutor: explicación, diseño pedagógico o consulta general.\n"
            "Responde solo con la categoría."
        )
        result = crear_llm(temperature=0).invoke([
            SystemMessage(content=prompt), HumanMessage(content=question)
        ])
        route = _text(result.content).strip().lower()
        route = next((x for x in ("documentos", "reporte", "analisis", "calculo", "tutor") if x in route),
                     _heuristic_route(question))
    except Exception:
        route = _heuristic_route(question)
    return {"route": route}


def router(state: AgentState) -> Literal["tutor", "calculo", "documentos", "analisis_investigador", "reporte"]:
    route = state.get("route", "tutor")
    if route == "analisis":
        return "analisis_investigador"
    return route if route in {"tutor", "calculo", "documentos", "reporte"} else "tutor"


def _agent_answer(state: AgentState, instruction: str) -> str:
    system = f"""Eres {AGENT_NAME}, {ROLE}.
Responde en español, con rigor técnico y lenguaje didáctico para aprendices del SENA.
Explica supuestos, unidades y pasos cuando aplique. No inventes datos de placa, rangos,
calibraciones ni requisitos normativos. Distingue claramente entre ejemplo académico
y procedimiento real. No ordenes intervenir equipos energizados ni puentear interlocks.
No controlas PLC, DCS, SCADA ni equipos físicos.
{instruction}"""
    agent = create_agent(model=crear_llm(), tools=TOOLS_BASE, system_prompt=system)
    messages = list(state.get("history", [])) + [HumanMessage(content=state["question"])]
    result = agent.invoke({"messages": messages})
    return _text(result["messages"][-1].content)


def tutor_node(state: AgentState) -> dict:
    return {"answer": _agent_answer(
        state,
        "Actúa como tutor experto. Adapta la explicación al nivel del aprendiz y usa ejemplos de procesos industriales."
    )}


def calculation_node(state: AgentState) -> dict:
    return {"answer": _agent_answer(
        state,
        "Prioriza las herramientas de cálculo disponibles. Muestra fórmula, sustitución, resultado y unidades. "
        "Verifica límites y advierte cuando el resultado esté fuera del rango."
    )}


def documents_node(state: AgentState) -> dict:
    context, sources = obtener_motor().buscar(state["question"])
    if not context:
        return {
            "answer": "No encontré información coincidente en los documentos cargados. Adjunta el manual, ficha técnica o procedimiento pertinente para responder con evidencia.",
            "sources": [],
        }
    prompt = ChatPromptTemplate.from_messages([
        ("system", f"""Eres {AGENT_NAME}, tutor de instrumentación industrial.
Responde solo con la información del contexto documental. Si falta información,
dilo explícitamente. No completes vacíos con suposiciones ni presentes el contenido
como una norma vigente si el documento no lo acredita. Cita nombre de archivo y página."""),
        ("human", "Contexto recuperado:\n{context}\n\nPregunta:\n{question}")
    ])
    answer = (prompt | crear_llm(temperature=0.1) | StrOutputParser()).invoke(
        {"context": context, "question": state["question"]}
    )
    return {"answer": answer, "sources": sources}


def investigator_node(state: AgentState) -> dict:
    context, sources = obtener_motor().buscar(state["question"], k=7)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres un investigador técnico. Identifica datos disponibles, incógnitas y posibles hipótesis. No inventes mediciones."),
        ("human", "Caso:\n{question}\n\nDocumentación recuperada:\n{context}\n\nOrganiza hechos, incógnitas e hipótesis.")
    ])
    research = (prompt | crear_llm(temperature=0.2) | StrOutputParser()).invoke(
        {"question": state["question"], "context": context or "No hay documentos coincidentes."}
    )
    return {"research": research, "sources": sources}


def analyst_node(state: AgentState) -> dict:
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Eres analista de instrumentación y control. Separa hechos de hipótesis, analiza causas posibles y prioriza verificaciones seguras. No indiques maniobras peligrosas."),
        ("human", "Consulta:\n{question}\n\nInvestigación:\n{research}\n\nElabora análisis técnico estructurado.")
    ])
    analysis = (prompt | crear_llm(temperature=0.2) | StrOutputParser()).invoke(
        {"question": state["question"], "research": state.get("research", "")}
    )
    return {"analysis": analysis}


def writer_node(state: AgentState) -> dict:
    prompt = ChatPromptTemplate.from_messages([
        ("system", f"Eres {AGENT_NAME}. Redacta una respuesta técnica y pedagógica en español. Incluye límites, datos faltantes y precauciones."),
        ("human", "Caso:\n{question}\n\nAnálisis:\n{analysis}\n\nRedacta la respuesta final.")
    ])
    answer = (prompt | crear_llm(temperature=0.3) | StrOutputParser()).invoke(
        {"question": state["question"], "analysis": state.get("analysis", "")}
    )
    return {"answer": answer}


def report_node(state: AgentState) -> dict:
    llm = crear_llm(temperature=0.1)
    prompt = (
        "Elabora un reporte técnico educativo a partir de la solicitud. "
        "No inventes valores medidos, especificaciones ni resultados de pruebas. "
        "Si faltan datos, indícalo en hallazgos o precauciones. "
        "Incluye recomendaciones seguras y verificables."
    )
    try:
        structured = llm.with_structured_output(ReporteTecnico).invoke([
            SystemMessage(content=prompt),
            HumanMessage(content=state["question"]),
        ])
        answer = structured.model_dump_json(indent=2)
        return {"answer": answer, "structured_report": structured.model_dump()}
    except Exception as exc:
        fallback = llm.invoke([
            SystemMessage(content=prompt + " Devuelve el reporte con títulos y listas en texto."),
            HumanMessage(content=state["question"]),
        ])
        return {"answer": _text(fallback.content) + f"\n\nNota: no se pudo validar salida Pydantic ({type(exc).__name__})."}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("coordinator", coordinator)
    graph.add_node("tutor", tutor_node)
    graph.add_node("calculo", calculation_node)
    graph.add_node("documentos", documents_node)
    graph.add_node("analisis_investigador", investigator_node)
    graph.add_node("analisis_analista", analyst_node)
    graph.add_node("analisis_redactor", writer_node)
    graph.add_node("reporte", report_node)

    graph.add_edge(START, "coordinator")
    graph.add_conditional_edges("coordinator", router, {
        "tutor": "tutor",
        "calculo": "calculo",
        "documentos": "documentos",
        "analisis_investigador": "analisis_investigador",
        "reporte": "reporte",
    })
    graph.add_edge("analisis_investigador", "analisis_analista")
    graph.add_edge("analisis_analista", "analisis_redactor")
    for node in ("tutor", "calculo", "documentos", "analisis_redactor", "reporte"):
        graph.add_edge(node, END)
    return graph.compile()
