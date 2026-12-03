"""Herramientas deterministas para cálculos de instrumentación."""
from langchain_core.tools import tool


@tool
def escalar_corriente(corriente_ma: float, rango_minimo: float, rango_maximo: float) -> str:
    """Convierte una señal lineal de 4-20 mA a unidades de ingeniería.
    Parámetros: corriente_ma, rango_minimo y rango_maximo del instrumento."""
    if rango_maximo <= rango_minimo:
        return "Error: el rango máximo debe ser mayor que el mínimo."
    if not 3.6 <= corriente_ma <= 21.0:
        return "Advertencia: corriente fuera del rango diagnóstico habitual 3.6-21 mA. Verifica el transmisor y su configuración."
    porcentaje = (corriente_ma - 4.0) / 16.0
    valor = rango_minimo + porcentaje * (rango_maximo - rango_minimo)
    return (f"Señal: {corriente_ma:.3f} mA | Porcentaje de span: {porcentaje*100:.2f}% | "
            f"Valor escalado: {valor:.4f} unidades de ingeniería. "
            "Comprueba si la señal está dentro del rango operativo 4-20 mA.")


@tool
def calcular_corriente(valor_proceso: float, rango_minimo: float, rango_maximo: float) -> str:
    """Calcula la corriente 4-20 mA correspondiente a una variable de proceso."""
    if rango_maximo <= rango_minimo:
        return "Error: el rango máximo debe ser mayor que el mínimo."
    porcentaje = (valor_proceso - rango_minimo) / (rango_maximo - rango_minimo)
    corriente = 4.0 + 16.0 * porcentaje
    estado = "dentro del rango" if 4.0 <= corriente <= 20.0 else "fuera del rango configurado"
    return f"Porcentaje de span: {porcentaje*100:.2f}% | Corriente calculada: {corriente:.3f} mA ({estado})."


@tool
def convertir_unidades(valor: float, unidad_origen: str, unidad_destino: str) -> str:
    """Convierte presión (Pa, kPa, MPa, bar, psi), temperatura (C, F, K) o longitud (m, mm)."""
    a, b = unidad_origen.strip().lower(), unidad_destino.strip().lower()
    grupos = {
        "presion": {"pa": 1.0, "kpa": 1e3, "mpa": 1e6, "bar": 1e5, "psi": 6894.757293},
        "longitud": {"m": 1.0, "mm": 0.001},
    }
    for unidades in grupos.values():
        if a in unidades and b in unidades:
            resultado = valor * unidades[a] / unidades[b]
            return f"{valor:g} {unidad_origen} = {resultado:.6g} {unidad_destino}"
    temp = {"c", "°c", "f", "°f", "k"}
    if a in temp and b in temp:
        c = valor if a in {"c", "°c"} else (valor - 32) * 5 / 9 if a in {"f", "°f"} else valor - 273.15
        resultado = c if b in {"c", "°c"} else c * 9 / 5 + 32 if b in {"f", "°f"} else c + 273.15
        return f"{valor:g} {unidad_origen} = {resultado:.4f} {unidad_destino}"
    return "Unidades no compatibles o no soportadas. Revisa las unidades admitidas en la descripción de la herramienta."


@tool
def calcular_error_porcentual(valor_referencia: float, valor_medido: float) -> str:
    """Calcula error absoluto y error porcentual respecto al valor de referencia."""
    if valor_referencia == 0:
        return "No se puede calcular error porcentual con referencia igual a cero."
    error = valor_medido - valor_referencia
    porcentaje = abs(error) / abs(valor_referencia) * 100
    return f"Error (medido - referencia): {error:.6g} | Error porcentual absoluto: {porcentaje:.4f}%."


TOOLS_BASE = [
    escalar_corriente,
    calcular_corriente,
    convertir_unidades,
    calcular_error_porcentual,
]
