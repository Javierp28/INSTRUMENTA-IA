"""RAG ligero por búsqueda léxica; admite PDF, TXT, MD y CSV sin embeddings."""
import csv
import os
import re
import unicodedata
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = Path(os.getenv("DOCUMENTOS_DIR", str(BASE_DIR / "data" / "documentos")))
STOPWORDS = {
    "de", "la", "el", "los", "las", "en", "y", "a", "que", "es", "un", "una",
    "para", "con", "por", "su", "sus", "se", "del", "al", "lo", "como", "pero",
    "cuando", "muy", "este", "esta", "eso", "esa", "ese", "cual", "donde",
}


def tokens(text: str) -> set[str]:
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return {w for w in re.findall(r"[a-z0-9]+", text) if len(w) > 2 and w not in STOPWORDS}


class MotorRAG:
    def __init__(self):
        self.fragments: list[dict] = []
        self._load()

    def _load(self):
        if not DOCS_DIR.exists():
            DOCS_DIR.mkdir(parents=True, exist_ok=True)
        for path in sorted(DOCS_DIR.rglob("*")):
            if not path.is_file():
                continue
            suffix = path.suffix.lower()
            try:
                if suffix == ".pdf":
                    from pypdf import PdfReader
                    reader = PdfReader(str(path))
                    pages = [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]
                elif suffix in {".txt", ".md", ".csv"}:
                    pages = [(1, path.read_text(encoding="utf-8-sig", errors="replace"))]
                else:
                    continue
                for page_no, content in pages:
                    content = content.strip()
                    if not content:
                        continue
                    size, overlap = 1100, 150
                    start = 0
                    while start < len(content):
                        chunk = content[start:start + size]
                        if chunk.strip():
                            self.fragments.append({
                                "text": chunk,
                                "source": path.name,
                                "page": page_no,
                                "tokens": tokens(chunk),
                            })
                        start += max(1, size - overlap)
            except Exception as exc:
                print(f"[RAG] No se pudo leer {path.name}: {exc}")
        print(f"[RAG] {len(self.fragments)} fragmentos cargados desde {DOCS_DIR}")

    def buscar(self, question: str, k: int = 5) -> tuple[str, list[str]]:
        q = tokens(question)
        if not q:
            return "", []
        scored = []
        for item in self.fragments:
            common = q & item["tokens"]
            if common:
                score = len(common) / max(1, len(q)) + 0.15 * len(common) / max(1, len(item["tokens"]))
                scored.append((score, item))
        scored.sort(key=lambda x: x[0], reverse=True)
        chosen, sources = [], []
        for score, item in scored[:k]:
            if score <= 0:
                continue
            chosen.append(f"[{item['source']}, página {item['page']}]\n{item['text']}")
            sources.append(f"{item['source']} (pág. {item['page']})")
        return "\n\n".join(chosen), sorted(set(sources))


_motor = None


def obtener_motor() -> MotorRAG:
    global _motor
    if _motor is None:
        _motor = MotorRAG()
    return _motor
