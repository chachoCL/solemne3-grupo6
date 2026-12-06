"""Contenido del informe (Solemne III, Grupo 6). Genera entrega/Informe_Solemne3_Grupo6.docx y .pdf"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "build"))
from render_report import to_docx, to_pdf

URL_APP = "https://solemne3-grupo6git-nfxi4hphaekuqlrczwj6db.streamlit.app/"
URL_REPO = "https://github.com/chachoCL/solemne3-grupo6"
C = "Cuaderno 1"
FIG = ROOT / "figs"

cover = [
    ("Universidad San Sebastián", 13, True),
    ("Introducción a la Ciencia de Datos", 12, False),
    ("Solemne III: Desarrollo de proyecto de dashboard interactivo", 16, True),
    ("¿A quién llamar primero? Predicción de contratación de depósitos a plazo", 13, False),
    ("Grupo 6", 12, True),
    ("Integrantes: José Luna, David Ortega, Eydan Seguel, Erick Acuña, Vicente Leyton", 11, False),
    ("Conjunto de datos: Bank Marketing (bank-additional-full.csv), UCI Machine Learning Repository", 11, False),
    (f"Aplicación web: {URL_APP}", 11, False),
    (f"Repositorio (código, cuaderno y README): {URL_REPO}", 11, False),
    ("Nota: «Cuaderno 1, celda N» indica la N-ésima celda del cuaderno contando desde arriba las celdas de texto y de código "
     "(no el número de ejecución In [ ]).", 9, False),
]

B = []
h1 = lambda t: B.append(("h1", t)); h2 = lambda t: B.append(("h2", t)); p = lambda t: B.append(("p", t))
tbl = lambda rows, w=None: B.append(("table", rows, w))

h1("1. Comprensión del problema (1.1–1.5)")
p("**1.1** Las 3 preguntas de *Business Understanding* de CRISP-DM 1.0 y sus respuestas están en el Anexo A. "
  "**1.2 Contexto:** un banco portugués vende depósitos a plazo con campañas de telemarketing (2008–2010). Cada llamada tiene costo y solo "
  "11,3 % de los contactos contrata, por lo que el proceso a mejorar es la confección de la lista de llamadas de cada campaña. "
  "**1.3 Usuario:** el jefe de campaña de telemarketing, que decide a qué clientes llamar primero con una capacidad limitada de ejecutivos. "
  "**1.4 Pregunta analítica (clasificación):** ¿se puede predecir, antes de llamar, si un cliente contratará el depósito a plazo, para priorizar la lista? "
  "**1.5 Criterio de éxito (fijado antes de experimentar):** en el conjunto de prueba reservado, recall de la clase «sí» ≥ 0,60 y precisión de la "
  "clase «sí» ≥ 0,30. No detectar a un cliente que sí contrataría es más costoso que una llamada de más, pero la precisión debe ser al menos "
  "~2,7 veces la tasa base (11,3 %) para que priorizar sea mejor que llamar a todos (Cuaderno 1, celda 1).")

h1("2. Comprensión de los datos (2.1–2.7)")
p("**2.1** Preguntas de *Data Understanding* en el Anexo A. **2.2 Ficha** (Cuaderno 1, celda 4):")
tbl([["Campo", "Valor", "Campo", "Valor"],
     ["Nombre", "Bank Marketing (bank-additional-full.csv)", "Registros / variables", "41.188 / 20 de entrada + y"],
     ["URL / DOI", "archive.ics.uci.edu/dataset/222 · 10.24432/C5K306", "Unidad de análisis", "Un contacto telefónico con un cliente"],
     ["Autores", "S. Moro, P. Cortez, P. Rita (ISCTE-IUL, U. Minho)", "Variable objetivo", "y: ¿contrató depósito a plazo? (yes/no)"],
     ["Año", "2012 (UCI); artículo Moro et al., 2014", "Período de los datos", "mayo 2008 – noviembre 2010"]])
p("**2.3 Variables relevantes** (faltantes = valor «unknown», según la documentación UCI; Cuaderno 1, celda 6):")
v = [["age", "num.", "Edad (años)", "0"], ["job", "cat.", "Ocupación", "0,80"], ["marital", "cat.", "Estado civil", "0,19"],
     ["education", "cat.", "Nivel educacional", "4,20"], ["default", "cat.", "¿Crédito en mora?", "20,87"],
     ["housing", "cat.", "¿Crédito hipotecario?", "2,40"], ["loan", "cat.", "¿Crédito de consumo?", "2,40"],
     ["contact", "cat.", "Celular / fijo", "0"], ["month", "cat.", "Mes del contacto", "0"], ["day_of_week", "cat.", "Día del contacto", "0"],
     ["duration", "num.", "Duración llamada (s), excluida", "0"], ["campaign", "num.", "Contactos en esta campaña", "0"],
     ["pdays", "num.", "Días desde contacto previo (999=nunca)", "0"], ["previous", "num.", "Contactos en campañas previas", "0"],
     ["poutcome", "cat.", "Resultado campaña anterior", "0"], ["emp.var.rate", "num.", "Variación del empleo (trimestral)", "0"],
     ["cons.price.idx", "num.", "IPC (mensual)", "0"], ["cons.conf.idx", "num.", "Confianza del consumidor", "0"],
     ["euribor3m", "num.", "Euribor 3 meses (%)", "0"], ["nr.employed", "num.", "N.º de empleados (miles)", "0"]]
tbl([["Variable", "Tipo", "Descripción", "% falt.", "Variable", "Tipo", "Descripción", "% falt."]] +
    [v[i] + v[i + 10] for i in range(10)])
p("**2.4 Calidad** (Cuaderno 1, celdas 6–8): solo hay faltantes en 6 categóricas (máximo `default`, 20,87 %); 12 registros duplicados exactos; "
  "atípicos por rango intercuartílico (1,5·IQR): `campaign` 2.406 (5,8 %), `age` 469 (1,1 %), `cons.conf.idx` 447 (1,1 %), `previous` 5.625 "
  "(13,7 %, porque casi todos tienen 0) y `pdays` 82 entre los contactados antes (39.673 registros tienen 999 = nunca contactado). "
  "Objetivo: «no» 36.548 (88,73 %), «sí» 4.640 (11,27 %).")
B.append(("img", FIG / "g_exploratorios.png", 16.5, "Figura 1. G1, G2 y G3 (Cuaderno 1, celda 10)."))
p("**G1:** la clase «sí» es minoritaria (11,3 %), así que la exactitud no sirve y se usan recall/precisión de la clase positiva. "
  "**G2:** quien tuvo éxito en la campaña anterior contrata 65,1 %, contra 8,8 % de quien nunca fue contactado: el historial es una señal fuerte. "
  "**G3:** las contrataciones se concentran con Euribor bajo (< 1,5 %); el contexto económico del período pesa mucho y limita extrapolar a otros años.")
p("**2.5 ¿Datos sintéticos?** No. La documentación UCI (bank-additional-names.txt) indica que son contactos reales de un banco portugués "
  "(may-2008 a nov-2010) enriquecidos con indicadores públicos del Banco de Portugal, «casi idénticos» a los de Moro et al. (2014). "
  "**2.6 Limitaciones:** (1) antigüedad y contexto: crisis financiera 2008–2010 con Euribor de 5 % a 0,6 %; los patrones pueden no repetirse hoy; "
  "(2) representatividad: solo incluye clientes que el banco decidió llamar, no a todos los elegibles, y es un solo banco de Portugal; "
  "(3) variables ausentes: no hay ingresos, saldo ni identificador de cliente (no se pueden detectar clientes repetidos), y `duration` no es usable. "
  "**2.7 Muestra:** 80 % estratificada por `y` con semilla 6 (Cuaderno 1, celda 13). Se estratificó por `y` porque la clase «sí» es escasa: "
  "conservar su proporción evita que la muestra cambie la tasa base y las métricas. Resultado: 32.950 registros.")
tbl([["y", "Completo (n)", "Completo (%)", "Muestra (n)", "Muestra (%)"],
     ["no", "36.548", "88,73", "29.238", "88,73"], ["sí", "4.640", "11,27", "3.712", "11,27"]])

h1("3. Preparación de los datos (3.1–3.6)")
p("**3.1** Preguntas de *Data Preparation* en el Anexo A. **3.2 Transformaciones** (Cuaderno 1, celda 15):")
tbl([["Transformación", "Por qué", "Antes (reg × var)", "Después"],
     ["Eliminar duplicados exactos", "Mismo registro repetido; inflaría su peso", "32.950 × 20", "32.940 × 20"],
     ["Eliminar `duration`", "Solo se conoce después de la llamada (fuga, nota UCI)", "32.940 × 20", "32.940 × 19"],
     ["«unknown» como categoría (sin imputar)", "Es informativo (p. ej. `default`); la doc. UCI lo permite", "32.940 × 19", "32.940 × 19"],
     ["One-hot (10 cat.) + escalado estándar (9 num.)", "Requerido por los modelos; dentro del Pipeline, ajustado solo en entrenamiento", "32.940 × 19", "62 columnas (70 con variables nuevas)"],
     ["Mantener atípicos", "Son valores reales (p. ej. 40 llamadas); árboles robustos", "32.940 × 19", "32.940 × 19"],
     ["Partición 70/30 estratificada (semilla 6)", "Prueba reservada para la evaluación final", "32.940", "23.058 / 9.882"]])
p("**3.3 PCA** (ajustado con entrenamiento, celda 19): tras codificar hay 62 columnas y se necesitan **13 componentes** para llegar a 80,7 % de varianza "
  "acumulada. **No se usa** en el modelado: los bosques no requieren reducir dimensión con 62 columnas y los componentes impedirían explicar al usuario "
  "qué variables influyen. **3.4 Variables nuevas con IA** (Claude vía Hermes Agent, revisadas por el grupo): `contactado_antes` (pdays ≠ 999), "
  "`contactos_totales` (campaign + previous), `sin_creditos` (sin hipotecario ni consumo) y `grupo_edad` (5 tramos). Con el mismo bosque y CV de 5 "
  "particiones en entrenamiento (celda 21), la PR-AUC pasa de 0,4628 ± 0,021 a 0,4634 ± 0,020 y la ROC-AUC de 0,7928 a 0,7925: **efecto nulo** "
  "dentro del error. Por importancia (celda 22) `contactado_antes` queda 7.ª de 70 y `contactos_totales` 14.ª. Se mantienen porque facilitan "
  "la interpretación y no empeoran el modelo, declarando que no mejoran la métrica.")
p("**3.5 Decisiones que podrían cambiar los resultados:** (a) **no balancear con sobremuestreo** sino usar `class_weight` y mover el umbral: evita "
  "registros artificiales y el umbral se elige con predicciones fuera de pliegue; otro umbral cambia el equilibrio recall/precisión (ver dashboard). "
  "(b) **Mantener atípicos y «unknown»**: eliminarlos borraría 5,8 % de registros por `campaign` y ~21 % por `default`, cambiando la población. "
  "(c) **Eliminar `duration`**: con ella las métricas subirían mucho, pero el modelo sería inútil antes de llamar. "
  "**3.6 Cambios de pregunta o criterio:** no hubo cambios en la pregunta ni en el umbral. Tras la revisión con IA se **agregó** una validación temporal "
  "como verificación adicional (sección 6), sin reemplazar el criterio original.")

h1("4. Modelado (4.1–4.6)")
p("**4.1** Preguntas de *Modeling* en el Anexo A. **4.2 Técnica:** clasificación binaria. Métricas: **recall y precisión de la clase «sí»** (miden "
  "directamente el criterio: contratantes captados y acierto de las llamadas), **F1** (equilibrio) y **PR-AUC**, adecuada con 11 % de positivos "
  "porque, a diferencia de la exactitud o la ROC-AUC, no se infla con la clase mayoritaria (una lista al azar tiene PR-AUC ≈ 0,113). "
  "**4.3 Validación:** partición 70/30 estratificada (semilla 6); hiperparámetros con GridSearchCV de 5 particiones estratificadas sobre entrenamiento; el "
  "umbral se elige con predicciones fuera de pliegue del entrenamiento (máximo F1 con recall ≥ 0,60). La prueba se usó una sola vez (celda 28). "
  "**4.4 Línea base:** árbol de decisión de profundidad 3 con `class_weight=balanced` (umbral 0,363; celda 24); como referencia, el clasificador de clase "
  "mayoritaria tiene recall 0. **4.5 Alternativo:** bosque aleatorio con las 19 variables + 4 nuevas, `class_weight=balanced_subsample`. Grilla "
  "(celda 25): n_estimators 300; max_depth {6, 10, 16}; min_samples_leaf {5, 20}; max_features {sqrt, 0,3} (12 combinaciones). Elegido: max_depth 10, "
  "min_samples_leaf 5, max_features sqrt (PR-AUC CV 0,466); umbral 0,522 (celda 26).")
p("**4.6 Fuga de información** (celdas 31 y 37): **¿Variables no disponibles al decidir? Sí había una y se eliminó:** `duration`. Las demás se conocen "
  "antes de llamar: datos del cliente, historial y los indicadores económicos del mes en curso. `campaign` incluye la llamada que se planifica, pero el "
  "número de intento es conocido al armar la lista; sin ella ni `contactos_totales` la PR-AUC CV casi no cambia (0,461 vs 0,466). "
  "**¿Escalado, imputación y selección solo con entrenamiento? Sí:** todo está dentro de un Pipeline que se ajusta en cada pliegue de entrenamiento; "
  "no se imputó y no hubo selección automática de variables. **¿Duplicados entre entrenamiento y prueba? No hay duplicados exactos** (se eliminaron antes "
  "de partir); 551 filas de prueba (5,6 %) comparten las 19 variables con alguna de entrenamiento: son perfiles comunes (p. ej. misma edad, oficio y mes), "
  "no el mismo registro, pero sin identificador de cliente no se puede descartar que sean la misma persona.")

h1("5. Evaluación técnica (5.1–5.3)")
p("**5.1–5.2** Resultados en la prueba reservada (n = 9.882; celdas 28, 29 y 35):")
tbl([["Modelo (umbral)", "Recall sí", "Precisión sí", "F1 sí", "ROC-AUC", "PR-AUC", "% a llamar", "Matriz [VN FP; FN VP]"],
     ["Clase mayoritaria (0,5)", "0,000", "0,000", "0,000", "0,500", "0,113", "0,0", "[8.769 0; 1.113 0]"],
     ["Línea base: árbol prof. 3 (0,363)", "0,611", "0,379", "0,468", "0,782", "0,372", "18,1", "[7.657 1.112; 433 680]"],
     ["**Bosque aleatorio (0,522)**", "**0,619**", "**0,423**", "**0,502**", "**0,817**", "**0,478**", "16,5", "[7.828 941; 424 689]"]])
p("Por clase, el bosque obtiene en «no»: precisión 0,949, recall 0,893, F1 0,920; y en «sí»: precisión 0,423, recall 0,619, F1 0,502 (el árbol: «no» "
  "0,946/0,873/0,908; «sí» 0,379/0,611/0,468). Intervalos bootstrap del 95 % (celda 35): recall 0,588–0,646, precisión 0,398–0,446, y la mejora de "
  "PR-AUC sobre el árbol es 0,092–0,121, es decir, positiva con certeza razonable. **5.3 Modelo elegido: bosque aleatorio.** Con recall similar al árbol, "
  "llama a menos clientes (16,5 % vs 18,1 %) y acierta más (precisión +0,044); su PR-AUC es claramente mayor, lo que importa para ordenar la lista completa, "
  "no solo para un umbral. Es menos interpretable que el árbol, lo que se compensa con importancia por permutación.")

h1("6. Evaluación del problema (6.1–6.2)")
tbl([["Criterio de éxito (1.5)", "Valor obtenido", "¿Cumple?"],
     ["Recall clase «sí» ≥ 0,60 (prueba aleatoria)", "0,619 (IC95 0,588–0,646)", "Sí"],
     ["Precisión clase «sí» ≥ 0,30 (prueba aleatoria)", "0,423 (IC95 0,398–0,446)", "Sí"],
     ["Mismo criterio en validación temporal (verificación adicional, celda 33)", "recall 0,04–0,61; precisión 0,04–0,50", "Parcialmente (1 de 3 cortes)"]])
p("**Desempeño:** cumple el criterio en la partición aleatoria exigida (celda 39), pero con discriminación moderada (ROC-AUC 0,817). **Interpretación** "
  "(importancia por permutación, celda 40): las variables que más explican son `pdays` (contacto previo reciente), `euribor3m`, `nr.employed`, "
  "`emp.var.rate` y `contact` (celular). El modelo aprende sobre todo *cuándo* se contrata (períodos de tasas bajas) y *a quién* ya se contactó con éxito. "
  "**Limitaciones:** (1) **validación temporal débil**: entrenando con meses anteriores y probando en los siguientes, la ROC-AUC fue 0,41, 0,60 y 0,73 en "
  "tres cortes (celda 33) y la tasa de «sí» saltó de ~5 % a 31 %; el desempeño reportado no está garantizado en una campaña futura; "
  "(2) precisión 0,42: más de la mitad de las llamadas priorizadas no terminará en venta; (3) el modelo mide asociación bajo la política histórica de "
  "contacto, no el efecto de llamar; (4) sin identificador de cliente no se puede separar por persona.")

h1("7. Propuesta de aplicación (7.1–7.2)")
p("**7.1 Hallazgo:** al ordenar a los clientes de prueba por la probabilidad del modelo, el 10 % mejor puntuado contrata 51,2 % (lift 4,55) y el "
  "**20 % mejor puntuado concentra 65,8 % de todos los contratantes** (Cuaderno 1, celda 42, curva de ganancia; también en la pestaña 2 del dashboard). "
  "**7.2 Decisión:** el jefe de campaña de telemarketing puede usar el ranking para asignar primero a los ejecutivos el 20 % de clientes con mayor "
  "probabilidad y dejar el resto para cuando haya capacidad. **Antes de aplicarlo** se requiere: (a) reentrenar con datos recientes del banco, dado "
  "que la validación temporal mostró deterioro; y (b) un **piloto A/B** en una campaña real (mitad de la cartera con lista ordenada y mitad con el orden "
  "habitual), comparando ventas por llamada y costo por contratación.")

h1("8. Revisión crítica con IA (8.1–8.3)")
p("**8.1** Herramienta: GPT-6.1 (modelo «gpt-6.1-sol», vía API de chat compatible con OpenAI); fecha: 30-11-2026. La consulta completa y la respuesta "
  "(3 párrafos: coherencia, utilidad y errores, **8.2**) están en el Anexo B. **8.3** Contraste de observaciones:")
tbl([["Observación de la IA", "Decisión", "Evidencia de los datos", "Cambio realizado"],
     ["Grave: la partición aleatoria mezcla períodos; la validación temporal de la versión revisada (ROC-AUC 0,535) contradice el uso en campañas futuras.",
      "Aceptada; se corrigió la evaluación y se limitó la conclusión",
      "El 0,535 venía de un único corte temporal de la versión previa, reemplazado por cortes sucesivos (celda 33): ROC-AUC 0,41–0,73; la tasa de «sí» cambia de 5 % a 31 %.",
      "Validación por cortes sucesivos; criterio temporal «Parcialmente»; advertencia en el dashboard. La deriva no se corrige con estos datos: se exige reentrenar con datos recientes y piloto (7.2)."],
     ["Faltan intervalos de incertidumbre en métricas y diferencias entre modelos.", "Aceptada", "Celda 35: bootstrap de 1.000 remuestreos.",
      "Se reportan IC95 (recall 0,588–0,646; ΔPR-AUC 0,092–0,121)."],
     ["`campaign` incluye el contacto actual; podría no estar disponible al predecir.", "Rechazada con evidencia",
      "Celda 37: sin `campaign` ni `contactos_totales` la PR-AUC CV es 0,461 vs 0,466.",
      "Se explica en 4.6 que el n.º de intento se conoce al planificar; no se modifica el modelo."],
     ["Mantener variables nuevas sin mejora añade complejidad.", "Rechazada", "Celda 21: PR-AUC 0,4628 vs 0,4634 (sin pérdida).",
      "Se mantienen por interpretabilidad y se declara su efecto nulo (3.4)."],
     ["La prueba pudo usarse varias veces al comparar variables o modelos.", "Rechazada", "Celdas 21 y 25 usan solo entrenamiento; la prueba se usa en la celda 28.",
      "Ninguno; se explicita en 4.3."]])

h1("9. Despliegue (9.1–9.6)")
p(f"Dashboard en Streamlit con gráficos Plotly, publicado en Streamlit Community Cloud ({URL_APP}); código, datos, modelo y README con dependencias e "
  f"instrucciones de ejecución local en el repositorio (**9.5**). Contiene: contexto, fuente (UCI y Moro et al., 2014), hallazgo e implicación; métricas "
  f"del modelo elegido en prueba, idénticas a la celda 28, matriz de confusión, curva de ganancia e importancia de variables con títulos y unidades (**9.2**); "
  "formulario y carga de CSV que devuelven probabilidad, clase predicha y decil de prioridad usando el mismo Pipeline del cuaderno (**9.3**); validación de "
  "campos vacíos, no numéricos, fuera de rango o con categorías inválidas con mensajes que indican cómo corregir, sin detener la aplicación (**9.4**); y "
  "controles de exploración: umbral de decisión (actualiza recall, precisión, % a llamar y matriz de confusión), variable de segmentación, tipo de contacto, "
  "rango de edad y meses (actualizan el gráfico de tasas y los indicadores) (**9.6**).")

# ------------------------------------------------------------- anexos
B.append(("pb",))
h1("Anexo A. Preguntas CRISP-DM 1.0 (1.1, 2.1, 3.1, 4.1)")
tbl([["Req.", "Pregunta (tarea de la guía)", "Respuesta aplicada al caso"],
     ["1.1", "¿Cuál es el objetivo de negocio y cómo se mide su éxito? (Determine Business Objectives)",
      "Aumentar las contrataciones por llamada en campañas de depósitos. Éxito de negocio: más ventas con igual o menos llamadas; se medirá en un piloto."],
     ["1.1", "¿Qué recursos, restricciones y riesgos existen? (Assess Situation)",
      "Datos públicos UCI, Python y 5 integrantes. Restricción: solo datos 2008–2010 y sin `duration`. Riesgo: cambio del contexto económico."],
     ["1.1", "¿Cuál es el objetivo de minería de datos y su criterio? (Determine Data Mining Goals)",
      "Clasificar si el cliente contratará, antes de llamar. Criterio: recall «sí» ≥ 0,60 y precisión «sí» ≥ 0,30 en prueba."],
     ["2.1", "¿Qué datos se recolectaron y son suficientes? (Collect Initial Data)",
      "41.188 contactos con 20 variables y objetivo; suficientes para clasificar, aunque faltan ingresos/saldos e ID de cliente."],
     ["2.1", "¿Qué revelan las primeras exploraciones? (Explore Data)",
      "Desbalance (11,3 % «sí»), fuerte efecto de `poutcome` (65 % vs 9 %) y del Euribor; el período influye mucho."],
     ["2.1", "¿Cuál es la calidad de los datos? (Verify Data Quality)",
      "Sin nulos reales; «unknown» hasta 20,9 % en `default`; 12 duplicados; atípicos en `campaign`; `duration` es fuga."],
     ["3.1", "¿Qué datos se incluyen o excluyen y por qué? (Select Data)",
      "Se excluye `duration` (fuga) y los duplicados; se incluyen las 19 variables restantes, disponibles antes de llamar."],
     ["3.1", "¿Cómo se limpian los problemas detectados? (Clean Data)",
      "«unknown» como categoría, atípicos se mantienen por ser reales; no hay valores imposibles que corregir."],
     ["3.1", "¿Qué atributos derivados conviene construir? (Construct Data)",
      "4 variables con IA (contactado_antes, contactos_totales, sin_creditos, grupo_edad); efecto nulo en PR-AUC."],
     ["4.1", "¿Qué técnica de modelado es adecuada? (Select Modeling Technique)",
      "Clasificación: árbol de profundidad 3 como base interpretable y bosque aleatorio para capturar interacciones."],
     ["4.1", "¿Cómo se probará la calidad del modelo? (Generate Test Design)",
      "70/30 estratificado con semilla 6, CV de 5 particiones en entrenamiento para hiperparámetros y umbral; prueba una sola vez."],
     ["4.1", "¿Qué parámetros se ajustaron y cómo se valora el modelo? (Build/Assess Model)",
      "Grilla de 12 combinaciones (profundidad, hojas, max_features) por PR-AUC; se compara con la base en recall, precisión, F1 y PR-AUC."]])

h1("Anexo B. Consulta y respuesta de la IA (8.1–8.2)")
consulta = (ROOT / "build" / "consulta_ia.txt").read_text(encoding="utf-8").strip()
resp = (ROOT / "build" / "respuesta_ia.txt").read_text(encoding="utf-8").split("\n\n", 1)[1].strip()
p("**Herramienta:** GPT-6.1 (modelo «gpt-6.1-sol», API de chat compatible con OpenAI). **Fecha:** 30 de noviembre de 2026. **Consulta completa:**")
for par in consulta.split("\n"):
    if par.strip():
        p(par.strip())
p("**Respuesta completa de la IA:**")
for par in resp.split("\n\n"):
    p(par.strip())

h1("Anexo C. Declaración de contribuciones y uso de IA")
tbl([["Integrante", "Tareas realizadas"],
     ["José Luna", "Comprensión del problema y criterio de éxito (1), ficha y calidad de datos y muestra (2), coordinación del informe y exposición de apertura."],
     ["David Ortega", "Preparación de datos (3): transformaciones, PCA, variables nuevas con IA; partición y revisión de fuga (4.6)."],
     ["Eydan Seguel", "Modelado y evaluación técnica (4–6): línea base, bosque aleatorio, grilla, umbral, validación temporal y bootstrap."],
     ["Erick Acuña", "Propuesta de aplicación (7) y despliegue (9): dashboard Streamlit/Plotly, validación de entradas, README y demostración."],
     ["Vicente Leyton", "Evaluación del problema (6), revisión crítica con IA (8) y limitaciones; guion del video y revisión final del informe."]])
p("**Uso de IA:** se usó IA para programar (asistente Claude vía Hermes Agent), para proponer las variables nuevas (3.4) y para la revisión crítica (8, GPT-6.1). "
  "Todas las salidas se verificaron ejecutando el cuaderno con semilla 6.")

out = ROOT / "entrega"; out.mkdir(exist_ok=True)
to_docx(B, cover, out / "Informe_Solemne3_Grupo6.docx")
to_pdf(B, cover, str(out / "Informe_Solemne3_Grupo6.pdf"), str(ROOT / "build"))
print("ok")
