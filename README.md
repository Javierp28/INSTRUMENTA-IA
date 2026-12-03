# INSTRUMENTA IA

Agente pedagógico especializado en instrumentación industrial y control de procesos.
Integra Groq, LangChain 1.x, LangGraph, memoria por sesión, herramientas deterministas,
búsqueda documental RAG, un flujo multiagente, salida Pydantic y FastAPI.

## 1. Requisitos
- Windows 10/11
- Miniconda o Anaconda
- Python 3.11
- Cuenta y API key de Groq
- Conexión a internet para consultar el modelo

## 2. Instalación en Anaconda Prompt
Abre Anaconda Prompt y ejecuta:

```bat
conda activate agentes
cd /d "D:\RUTA\A\INSTRUMENTA_IA"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si no tienes el entorno:
```bat
conda create -n agentes python=3.11 -y
conda activate agentes
```

## 3. Configurar Groq
Copia `.env.example` y renombra la copia como `.env`.
Edita `.env` y pega tu clave privada en `GROQ_API_KEY`.
No compartas esa clave ni la subas a GitHub o Railway como archivo.
Si una clave fue publicada o compartida anteriormente, revócala y genera otra.
Comprueba en la consola de Groq que el modelo indicado en `GROQ_MODEL` esté habilitado
para tu cuenta. Puedes cambiarlo sin editar código.

## 4. Ejecutar localmente
Desde la carpeta donde está `main.py`:
```bat
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
Abre:
- Interfaz: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Estado: http://127.0.0.1:8000/health

Detén el servidor con Ctrl+C.

## 5. Documentos propios (RAG)
Copia manuales, fichas técnicas, procedimientos autorizados y documentos PDF/TXT/MD/CSV
a `data/documentos/`. El motor carga los documentos al iniciar el servidor; reinícialo
cuando agregues o reemplaces archivos. La búsqueda es léxica, no semántica, y puede no
encontrar contenido si se usan términos distintos. Verifica siempre las fuentes recuperadas.

Los dos documentos iniciales son material didáctico de ejemplo, no documentación oficial
ni sustituyen manuales del fabricante, normas, procedimientos ni evaluación de riesgos.

## 6. Pruebas sugeridas
1. `Explícame la diferencia entre sensor y transmisor.`
2. `Un transmisor de 0 a 10 bar entrega 12 mA. ¿Qué presión representa?`
3. `Convierte 250 kPa a bar.`
4. `Diseña una guía de aprendizaje sobre la medición de nivel.`
5. `Consulta la guía básica de instrumentación que está en los documentos.`

## 7. API
- `POST /chat` con `{"mensaje":"...","session_id":"aprendiz-01"}`
- `POST /agent` con `{"tarea":"...","contexto":"...","session_id":"aprendiz-01"}`
- `DELETE /sessions/{session_id}`
- `GET /health`
- `GET /health/detail`
- `GET /tools/scale?current_ma=12&minimum=0&maximum=10`

## 8. Despliegue en Railway
1. Sube la carpeta del proyecto a un repositorio Git privado. No incluyas `.env`.
2. En Railway crea un proyecto y despliega desde el repositorio.
3. En Variables del servicio configura:
   - `GROQ_API_KEY`
   - `GROQ_MODEL`
   - `AGENT_NAME`
   - `AGENT_ROLE`
   - `TEMPERATURE`
   - `MAX_TOKENS`
   - `MEMORY_TYPE`
   - `MEMORY_WINDOW_SIZE`
   - `DOCUMENTOS_DIR=data/documentos`
4. Railway detecta `requirements.txt` y `railway.json`. El comando de inicio usa el puerto `$PORT`.
5. Genera un dominio público en Settings > Networking > Public Networking.
6. Comprueba `https://TU-DOMINIO/health` y luego abre la raíz `/`.

Incluye los documentos RAG en el repositorio si tienes autorización para publicarlos.
Railway usa almacenamiento efímero por defecto en muchos despliegues: no guardes allí
documentos cargados por usuarios como si fueran permanentes sin configurar almacenamiento persistente.

## 9. Seguridad, límites y uso pedagógico
- INSTRUMENTA IA es un asistente de aprendizaje y apoyo técnico.
- No se conecta a PLC, DCS, SCADA, sensores ni actuadores.
- No realiza maniobras, calibraciones físicas ni cambios de setpoints.
- No sustituye procedimientos del centro, manuales del fabricante, normas aplicables,
  análisis de riesgos ni supervisión de personal competente.
- Los cálculos asumen linealidad 4-20 mA cuando así se indica; comprueba rango, unidades,
  configuración, diagnóstico y documentación del instrumento.
- La memoria es temporal en RAM; se pierde al reiniciar el proceso y no es un sistema
  multiusuario persistente.
- La clasificación automática es orientativa; el coordinador usa un respaldo heurístico.
- No incluyas datos sensibles, credenciales ni información operacional restringida.

## 10. Arquitectura
`main.py` (FastAPI) -> `AgentService` (memoria) -> `LangGraph` (coordinador):
- tutor: agente conversacional con herramientas
- calculo: agente con herramientas de instrumentación
- documentos: RAG con archivos locales
- analisis: investigador -> analista -> redactor
- reporte: salida estructurada Pydantic

## 11. Nota de versiones
El archivo requirements conserva las versiones principales de LangChain/Groq compartidas
en la Sesión 6 del curso y deja que pip resuelva una versión compatible de LangGraph 1.x.
Si pip informa conflicto de dependencias, no mezcles instalaciones de la sesión anterior:
comparte el texto completo de `pip check` y el error de instalación para ajustar el conjunto.
