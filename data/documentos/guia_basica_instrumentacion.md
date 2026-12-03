# Guía didáctica inicial de instrumentación industrial

**Material de apoyo académico de INSTRUMENTA IA.** No reemplaza manuales del fabricante,
procedimientos del centro de formación, hojas de datos, normas aplicables ni análisis de riesgos.

## Variables de proceso
- Presión: fuerza por unidad de área; unidades comunes: Pa, kPa, bar y psi.
- Temperatura: se expresa comúnmente en °C, °F o K.
- Nivel: altura o porcentaje de llenado de un recipiente.
- Caudal: cantidad de fluido por unidad de tiempo.

## Cadena de medición
Una cadena típica incluye elemento primario/sensor, transmisor, medio de transmisión,
sistema de control/indicador y, cuando aplica, elemento final de control.
La selección depende del proceso, fluido, rango, condiciones ambientales, materiales,
conexión, alimentación, señal y requisitos de seguridad.

## Señal analógica 4-20 mA
Para una señal lineal:
porcentaje = (I - 4 mA) / 16 mA × 100
valor = LRV + porcentaje_decimal × (URV - LRV)
donde LRV es el límite inferior configurado y URV el superior.
La relación es válida para un transmisor lineal correctamente configurado.
Una corriente fuera del rango esperado requiere consultar la configuración y documentación
del equipo; no se debe asumir una causa única.

## Lazo de control
Un lazo básico puede incluir transmisor, controlador, elemento final de control y proceso.
La variable medida se compara con el setpoint; el controlador calcula una acción para reducir
el error. La acción y el sentido directo/inverso dependen de la dinámica y configuración del lazo.

## Control PID
- Proporcional: responde al error actual.
- Integral: acumula el error en el tiempo.
- Derivativo: responde a la tendencia del error.
El ajuste requiere conocer la dinámica del proceso y seguir procedimientos autorizados.
No se deben cambiar parámetros de un proceso real solo a partir de una recomendación generada por IA.

## Diagnóstico responsable
Antes de formular conclusiones, registrar síntoma, variable, unidades, rango configurado,
lectura local/remota, estado de alimentación, condiciones del proceso, historial de alarmas
y documentación del fabricante. Toda intervención física debe realizarla personal autorizado
con los procedimientos de seguridad y bloqueo/etiquetado que correspondan.
