"""Servicio de agente con memoria por session_id."""
import os
from langchain_core.messages import HumanMessage, AIMessage
from core.graph import build_graph
from core.tools import TOOLS_BASE


class AgentService:
    def __init__(self):
        self.name = os.getenv("AGENT_NAME", "INSTRUMENTA IA")
        self.provider = "groq"
        self.model = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
        self.memory_type = os.getenv("MEMORY_TYPE", "window").lower()
        self.window = max(2, int(os.getenv("MEMORY_WINDOW_SIZE", "8")))
        self.histories: dict[str, list] = {}
        self.graph = build_graph()
        print(f"[OK] {self.name} listo | proveedor=Groq | modelo={self.model} | memoria={self.memory_type}")

    @property
    def tools(self):
        return [tool.name for tool in TOOLS_BASE]

    def chat(self, message: str, session_id: str = "web") -> dict:
        history = self.histories.setdefault(session_id, [])
        result = self.graph.invoke({
            "question": message,
            "history": list(history),
            "route": "tutor",
            "answer": "",
            "sources": [],
        })
        answer = result.get("answer", "No se generó una respuesta.")
        history.extend([HumanMessage(content=message), AIMessage(content=answer)])
        if self.memory_type == "window":
            history[:] = history[-self.window:]
        return {
            "respuesta": answer,
            "categoria": result.get("route", "tutor"),
            "fuentes": result.get("sources", []),
        }

    def clear_session(self, session_id: str) -> bool:
        return self.histories.pop(session_id, None) is not None
