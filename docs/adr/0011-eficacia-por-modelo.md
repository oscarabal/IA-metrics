# ADR 0011: Eficacia por modelo a partir del resultado de cada turno

- **Estado:** aceptada (fase 1)
- **Fecha:** 2026-12-01

## Contexto

Los dashboards miden bien lo que cuesta cada modelo (coste, tokens, coste por mensaje) y la fricción que
genera (errores evitables por herramienta y modelo, bucles, interrupciones), pero por separado y nunca
por unidad de trabajo. No responden a la pregunta «¿qué modelo rinde mejor por cada dólar?»:

- No hay resultado por turno. Los errores se cuentan por llamada, las interrupciones por sesión y el coste
  por mensaje; nada dice si una tarea salió limpia o hubo que pelearla.
- El dataset `tools` no se puede cruzar con `usage` en Grafana: el datasource Infinity y el `calc` de
  `/data` (ADR 0002) solo operan dentro de un mismo dataset.

El dataset `prompts` ya tiene una fila por turno (un prompt del usuario y todas las llamadas al modelo que lo
responden) con su `model` (el que más costó), `cost`, `tokens` y `messages`, en los dos colectores.

## Opciones consideradas

1. **Dataset nuevo `outcomes`** con una fila por turno.
2. **Columnas de resultado en `prompts`**: el turno ya está ahí, con su coste y su modelo.
3. **Calcularlo en Grafana** juntando `tools`, `interrupts` y `prompts`: Infinity no lo permite sin
   transformaciones frágiles (*join* por `prompt_id` sobre miles de filas).

## Decisión

Opción 2. Cada fila de `prompts` lleva, en los dos colectores y con los mismos nombres:

| Columna | Significado |
| --- | --- |
| `turns` | 1 (para sumar turnos al agrupar) |
| `calls` | llamadas a herramientas terminadas en el turno (hilo principal y subagentes) |
| `avoidable_errors` | de ellas, con error evitable (las mismas clases que el dataset `tools`) |
| `loop_calls` | llamadas repetidas con los mismos argumentos tres o más veces (la misma regla que D3) |
| `interrupted` | 1 si el usuario detuvo la respuesta |
| `retried` | 1 si, además, volvió a escribir antes de `D9_QUICK_RETRY_MS` (la misma ventana que D9) |
| `rejected` | 1 si el usuario rechazó una llamada o un plan (`user_rejected`, `plan_rejected`) |
| `clean` | 1 si el turno no tiene errores evitables, ni bucles, ni interrupción, ni rechazo |

`common/outcomes.py` define `loop_calls` y `clean` para que los dos colectores y las reglas D3 cuenten igual.

El panel **«Eficacia por modelo»** de cada dashboard agrupa `prompts` por modelo y calcula con `calc`:
% de turnos limpios, errores evitables cada 100 llamadas, % de turnos interrumpidos, reintentados y rechazados,
coste por turno y **coste por turno limpio** (coste total / turnos limpios), la métrica que une eficacia y coste.

Un turno limpio no dice cuántas iteraciones necesitó el usuario: un modelo que pide ocho prompts para lo que otro
resuelve en dos puede salir mejor en «coste por turno limpio», porque reparte el coste entre más turnos. Por eso el
panel añade **turnos por sesión** y **coste por sesión** (`distinct=session`; `calc` admite `distinct_session`). La
sesión aproxima la tarea: puede contener varias, y una sesión con varios modelos cuenta para cada uno.

### Privacidad

No se lee nada nuevo: las columnas salen de lo que el índice ya guardaba (estado y clase de error de cada
llamada, hash de sus argumentos, interrupciones, momento de cada prompt). Sin texto.

## Consecuencias

- **«Limpio» no es «correcto».** Un turno sin incidencias puede haber entregado algo equivocado, y uno con
  errores puede acabar bien. El panel mide fricción por unidad de trabajo, no calidad del resultado; su
  descripción lo dice.
- **Sesgo de selección.** Los modelos no reciben las mismas tareas (los difíciles van a los modelos
  grandes), así que comparar modelos en bruto puede engañar. Se mitiga filtrando por proyecto y, en la
  fase 2, por comando y agente.
- **Atribución del turno.** El turno se asigna al modelo que más costó; las llamadas de un subagente con
  otro modelo cuentan para él.
- **Muestras pequeñas.** El panel resalta los modelos con menos de 20 turnos en el rango.
- Las reglas D3 usan `outcomes.loop_calls`: misma definición de bucle en el informe y en el panel.

## Fase 2 (pendiente)

- `verified` / `verified_ok`: el turno lanzó tests o una compilación y el último terminó bien. Requiere
  clasificar en memoria el comando de Bash (como `coach/errors.py` con el texto de los errores) y, en
  OpenCode, comprobar si guarda el código de salida.
- Columnas `command` y `agent` en `prompts` para comparar modelos dentro del mismo tipo de trabajo.
- `corrected`: el siguiente prompt de la sesión corrige el turno («eso no», «sigue fallando»). Las correcciones sin
  interrupción hoy cuentan como turnos limpios. Sin texto solo se aproxima por tiempos; para que sea fiable habría que
  clasificar en memoria el comienzo del prompt (como `coach/errors.py`), respetando `PROMPT_TEXT`.
- Exponer las líneas añadidas y borradas (OpenCode `summary_additions/deletions`; en Claude Code, las
  métricas OTel `lines_of_code`).
