"""Dashboard – Priorización de llamadas para depósito a plazo (Grupo 6, Bank Marketing UCI).

Ejecutar localmente:  streamlit run app.py
"""
import io
import json
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

from bank_features import BASE_COLS, CATEGORIES, NUM_COLS, SEED, add_features, validate_record

ROOT = Path(__file__).parent
st.set_page_config(page_title="Bank Marketing · Grupo 6", page_icon="📞", layout="wide")


# ---------------------------------------------------------------- carga
@st.cache_data
def load_info():
    return json.loads((ROOT / "models" / "metricas.json").read_text(encoding="utf-8"))


@st.cache_data
def load_preds():
    return pd.read_csv(ROOT / "models" / "predicciones_prueba.csv")


@st.cache_data
def load_sample():
    d = pd.read_csv(ROOT / "data" / "muestra_grupo6.csv")
    d = add_features(d)
    d["contrató"] = (d["y"] == "yes").astype(int)
    return d


@st.cache_resource
def load_model():
    import joblib
    try:
        return joblib.load(ROOT / "models" / "modelo_final.joblib"), None
    except Exception as e:  # p. ej. versión distinta de scikit-learn: se reentrena con los mismos parámetros
        from sklearn.ensemble import RandomForestClassifier
        from bank_features import make_pipeline
        info = load_info()
        d = pd.read_csv(ROOT / "data" / "muestra_grupo6.csv")
        d = d[~d.drop(columns="orden").duplicated()]
        params = {k.replace("clf__", ""): v for k, v in info["mejores_parametros"].items()}
        m = make_pipeline(RandomForestClassifier(class_weight="balanced_subsample", random_state=SEED, n_jobs=-1, **params))
        from sklearn.model_selection import train_test_split
        X, y = d[BASE_COLS], (d["y"] == "yes").astype(int)
        Xtr, _, ytr, _ = train_test_split(X, y, test_size=0.30, stratify=y, random_state=SEED)
        return m.fit(Xtr, ytr), f"Modelo reentrenado al iniciar ({type(e).__name__})."


info = load_info()
preds = load_preds()
sample = load_sample()
model, model_note = load_model()
UMBRAL = float(info["umbral"])
MES = ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]

# ---------------------------------------------------------------- encabezado
st.title("📞 ¿A quién llamar primero? Predicción de contratación de depósitos a plazo")
st.caption("Grupo 6 · Introducción a la Ciencia de Datos · Usuario: jefe/a de campaña de telemarketing del banco")

tab_ctx, tab_res, tab_exp, tab_new = st.tabs(
    ["1 · Contexto y hallazgo", "2 · Resultados del modelo", "3 · Exploración de segmentos", "4 · Evaluar un cliente nuevo"])

# ---------------------------------------------------------------- 1 contexto
with tab_ctx:
    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Contexto")
        st.markdown(
            "Un banco portugués vende depósitos a plazo mediante campañas de **llamadas telefónicas**. "
            "Solo ~11 % de los clientes contactados contrata, así que llamar a todos es caro. "
            "Este panel apoya la decisión del **jefe de campaña**: *qué clientes poner primero en la lista de llamadas*.\n\n"
            "**Pregunta:** ¿se puede predecir, antes de llamar, si un cliente contratará el depósito?\n\n"
            "**Técnica:** clasificación con bosque aleatorio (comparado con un árbol de profundidad 3 como línea base).")
        st.subheader("Fuente de datos")
        st.markdown(
            "- *Bank Marketing* (bank-additional-full.csv), UCI Machine Learning Repository, "
            "[archive.ics.uci.edu/dataset/222](https://archive.ics.uci.edu/dataset/222/bank+marketing), DOI 10.24432/C5K306.\n"
            "- Moro, Cortez y Rita (2014). *A data-driven approach to predict the success of bank telemarketing*. Decision Support Systems.\n"
            f"- Muestra de trabajo: 80 % estratificado por la variable objetivo, semilla {SEED}. "
            f"Entrenamiento {info['n_train']:,} y prueba {info['n_test']:,} registros (70/30 estratificado).\n"
            "- Datos reales de 2008–2010 (no sintéticos). Se excluye la duración de la llamada porque solo se conoce después de llamar.")
    with c2:
        g = pd.DataFrame(info["ganancia"])
        top2 = g.loc[1, "% acumulado de 'sí' captados"]
        lift1 = g.loc[0, "lift"]
        st.subheader("Hallazgo principal")
        st.metric("Contratantes captados llamando al 20 % mejor puntuado", f"{top2:.0f} %",
                  help="Cuaderno 1, sección 7 (curva de ganancia por decil, conjunto de prueba).")
        st.metric("Lift del primer decil", f"{lift1:.1f}×", help="Tasa de contratación del 10 % mejor puntuado / tasa promedio.")
        st.info(f"**Implicación para la decisión:** ordenar la lista por la probabilidad del modelo permite contactar primero "
                f"al 20 % de clientes que concentra ~{top2:.0f} % de las contrataciones (prueba con partición aleatoria). "
                "Antes de aplicarlo se recomienda un **piloto A/B** en una campaña real (lista ordenada vs. orden habitual).")
    st.subheader("Limitaciones principales")
    st.markdown(
        f"1. **Validación temporal:** entrenando con meses anteriores y probando con los siguientes, el ROC-AUC baja a "
        f"{min(info['temporal']['ROC-AUC']):.2f}–{max(info['temporal']['ROC-AUC']):.2f} (vs {info['metricas_prueba']['ROC-AUC']:.2f} en la prueba aleatoria). "
        "Las variables económicas (Euribor, empleo) dominan y cambian en el tiempo: el modelo debe reentrenarse con datos recientes y probarse en un piloto.\n"
        f"2. Sin la duración de la llamada el poder predictivo es moderado (precisión {info['metricas_prueba']['precisión (sí)']:.2f}): "
        "más de la mitad de las llamadas priorizadas no terminará en venta.\n"
        "3. Las categorías `unknown` (p. ej. `default`) se tratan como información; el modelo no explica causas, solo asociaciones.")

# ---------------------------------------------------------------- 2 resultados
with tab_res:
    st.subheader("Desempeño del modelo elegido (bosque aleatorio) en el conjunto de prueba reservado")
    m = info["metricas_prueba"]; b = info["metricas_base"]
    cols = st.columns(5)
    cols[0].metric("Recall clase «sí»", f"{m['recall (sí)']:.3f}", f"{m['recall (sí)'] - b['recall (sí)']:+.3f} vs base")
    cols[1].metric("Precisión clase «sí»", f"{m['precisión (sí)']:.3f}", f"{m['precisión (sí)'] - b['precisión (sí)']:+.3f} vs base")
    cols[2].metric("F1 clase «sí»", f"{m['F1 (sí)']:.3f}", f"{m['F1 (sí)'] - b['F1 (sí)']:+.3f} vs base")
    cols[3].metric("ROC-AUC", f"{m['ROC-AUC']:.3f}")
    cols[4].metric("PR-AUC", f"{m['PR-AUC']:.3f}", help=f"Un modelo al azar tendría PR-AUC ≈ {info['tasa_base']:.3f} (tasa base).")
    st.caption(f"Umbral oficial = {UMBRAL:.3f}, elegido con predicciones fuera de pliegue del entrenamiento (máx. F1 con recall ≥ 0,60). "
               "Criterio de éxito: recall ≥ 0,60 y precisión ≥ 0,30. Valores idénticos al Cuaderno 1, sección 5.")

    st.markdown("#### Explora el umbral de decisión")
    umbral = st.slider("Umbral de probabilidad para incluir a un cliente en la lista de llamadas",
                       0.05, 0.95, float(UMBRAL), 0.001, format="%.3f",
                       help="Más bajo = se llama a más clientes (más recall, menos precisión).")
    yp = (preds["proba"] >= umbral).astype(int)
    r, p, f = recall_score(preds.y_real, yp), precision_score(preds.y_real, yp, zero_division=0), f1_score(preds.y_real, yp)
    k = st.columns(4)
    k[0].metric("Recall", f"{r:.3f}"); k[1].metric("Precisión", f"{p:.3f}"); k[2].metric("F1", f"{f:.3f}")
    k[3].metric("Clientes a llamar", f"{yp.mean() * 100:.1f} %")
    cumple = (r >= 0.60) and (p >= 0.30)
    (st.success if cumple else st.warning)(
        f"Con umbral {umbral:.2f} el criterio de éxito {'SÍ' if cumple else 'NO'} se cumple (recall ≥ 0,60 y precisión ≥ 0,30).")

    c1, c2 = st.columns(2)
    cm = confusion_matrix(preds.y_real, yp)
    fig = go.Figure(go.Heatmap(z=cm, x=["Predicho: no", "Predicho: sí"], y=["Real: no", "Real: sí"],
                               text=cm, texttemplate="%{text}", colorscale="Blues", showscale=False))
    fig.update_layout(title=f"Matriz de confusión (prueba, umbral {umbral:.2f}) · n.º de clientes",
                      yaxis_autorange="reversed", height=380)
    c1.plotly_chart(fig, width="stretch")
    g = pd.DataFrame(info["ganancia"])
    fig2 = go.Figure()
    fig2.add_bar(x=g["decil (10 % de clientes)"], y=g["tasa de 'sí' en el decil (%)"], name="Tasa de contratación del decil (%)")
    fig2.add_scatter(x=g["decil (10 % de clientes)"], y=g["% acumulado de 'sí' captados"], name="% acumulado de contratantes captados",
                     mode="lines+markers", yaxis="y")
    fig2.add_hline(y=info["tasa_base"] * 100, line_dash="dot", annotation_text="tasa promedio")
    fig2.update_layout(title="Ganancia por decil de probabilidad (1 = clientes mejor puntuados)",
                       xaxis_title="Decil de clientes ordenados por probabilidad", yaxis_title="%", height=380, legend=dict(orientation="h", y=-0.25))
    c2.plotly_chart(fig2, width="stretch")
    imp = pd.Series(info["importancia"]).sort_values()
    fig3 = px.bar(imp, orientation="h", labels={"value": "Caída de PR-AUC al permutar", "index": "Variable"},
                  title="¿Qué variables usa el modelo? (importancia por permutación en prueba)")
    fig3.update_layout(showlegend=False, height=380)
    st.plotly_chart(fig3, width="stretch")
    st.caption("Dominan el contacto previo (pdays) y las variables económicas (Euribor, n.º de empleados): el modelo aprende *cuándo* se contrata más, "
               "no solo *quién*. Por eso es sensible a cambios de contexto económico.")
    st.markdown("#### Advertencia: desempeño con validación temporal")
    tmp = pd.DataFrame(info["temporal"])
    st.dataframe(tmp, hide_index=True, width="stretch")
    st.caption("Entrenando solo con meses anteriores y probando con los siguientes (Cuaderno 1, sección de validación temporal) "
               "el desempeño cae y la tasa de contratación cambia mucho entre períodos. Las métricas de arriba (partición aleatoria) "
               "son optimistas para una campaña futura.")

# ---------------------------------------------------------------- 3 exploración
with tab_exp:
    st.subheader("Tasa de contratación por segmento (muestra de trabajo, n = %s)" % f"{len(sample):,}")
    c1, c2, c3 = st.columns(3)
    etiquetas = {"poutcome": "Resultado campaña anterior", "job": "Ocupación", "month": "Mes de contacto",
                 "grupo_edad": "Grupo de edad", "contact": "Tipo de contacto", "education": "Educación",
                 "day_of_week": "Día de la semana", "contactado_antes": "¿Contactado antes?"}
    var = c1.selectbox("Segmentar por", list(etiquetas), format_func=etiquetas.get)
    contactos = c2.multiselect("Tipo de contacto", ["cellular", "telephone"], default=["cellular", "telephone"])
    edad = c3.slider("Rango de edad (años)", 17, 98, (17, 98))
    meses = st.multiselect("Meses incluidos", MES, default=MES)
    f = sample[sample.contact.isin(contactos) & sample.age.between(*edad) & sample.month.isin(meses)]
    if f.empty:
        st.warning("No hay registros con esos filtros. Amplía el rango de edad o selecciona más meses/tipos de contacto.")
    else:
        t = f.groupby(var).agg(clientes=("contrató", "size"), tasa=("contrató", "mean")).reset_index()
        t["tasa (%)"] = (t.tasa * 100).round(1)
        orden = MES if var == "month" else None
        fig = px.bar(t, x=var, y="tasa (%)", text="tasa (%)", hover_data=["clientes"],
                     category_orders={"month": MES} if orden else None,
                     labels={var: etiquetas[var], "tasa (%)": "% que contrató"},
                     title=f"% de clientes que contrató según {etiquetas[var].lower()}")
        fig.add_hline(y=f.contrató.mean() * 100, line_dash="dot", annotation_text=f"promedio filtrado {f.contrató.mean()*100:.1f} %")
        st.plotly_chart(fig, width="stretch")
        k = st.columns(3)
        k[0].metric("Clientes en el filtro", f"{len(f):,}")
        k[1].metric("Tasa de contratación", f"{f.contrató.mean() * 100:.1f} %")
        k[2].metric("Euribor 3m promedio", f"{f.euribor3m.mean():.2f} %")
        fig_b = px.box(f, x="y", y="euribor3m", color="y", labels={"y": "¿Contrató?", "euribor3m": "Euribor 3 meses (%)"},
                       title="Euribor 3 meses según resultado (segmento filtrado)")
        st.plotly_chart(fig_b, width="stretch")
        st.caption("Lectura: segmentos con barra sobre la línea punteada convierten más que el promedio del filtro. "
                   "Son asociaciones observadas en 2008–2010, no efectos causales.")

# ---------------------------------------------------------------- 4 nuevo registro
def predecir(df_in: pd.DataFrame) -> pd.DataFrame:
    X = df_in[BASE_COLS].copy()
    for c in NUM_COLS:
        X[c] = pd.to_numeric(X[c])
    proba = model.predict_proba(X)[:, 1]
    cortes = np.quantile(preds["proba"], np.linspace(0, 1, 11))
    decil = 10 - np.clip(np.searchsorted(cortes, proba, side="right") - 1, 0, 9)
    return pd.DataFrame({"probabilidad de contratar": proba.round(3),
                         "clase predicha": np.where(proba >= UMBRAL, "SÍ – llamar con prioridad", "NO – baja prioridad"),
                         "decil de prioridad (1 = mejor)": decil})


with tab_new:
    if model_note:
        st.info(model_note)
    st.subheader("Evaluar un cliente antes de llamarlo")
    st.caption(f"El modelo devuelve la probabilidad de contratar y la clase con el umbral oficial ({UMBRAL:.3f}). "
               "No se pide la duración de la llamada porque no se conoce antes de llamar.")
    modo = st.radio("Forma de ingreso", ["Formulario", "Archivo CSV"], horizontal=True)
    if modo == "Formulario":
        with st.form("cliente"):
            a, b_, c = st.columns(3)
            rec = {}
            rec["age"] = a.text_input("Edad (años)", "35")
            rec["job"] = a.selectbox("Ocupación", [""] + CATEGORIES["job"], index=1)
            rec["marital"] = a.selectbox("Estado civil", [""] + CATEGORIES["marital"], index=2)
            rec["education"] = a.selectbox("Educación", [""] + CATEGORIES["education"], index=7)
            rec["default"] = a.selectbox("¿Crédito en mora?", [""] + CATEGORIES["default"], index=1)
            rec["housing"] = b_.selectbox("¿Crédito hipotecario?", [""] + CATEGORIES["housing"], index=1)
            rec["loan"] = b_.selectbox("¿Crédito de consumo?", [""] + CATEGORIES["loan"], index=1)
            rec["contact"] = b_.selectbox("Tipo de contacto", [""] + CATEGORIES["contact"], index=1)
            rec["month"] = b_.selectbox("Mes de la llamada", [""] + CATEGORIES["month"], index=3)
            rec["day_of_week"] = b_.selectbox("Día de la llamada", [""] + CATEGORIES["day_of_week"], index=1)
            rec["poutcome"] = c.selectbox("Resultado campaña anterior", [""] + CATEGORIES["poutcome"], index=2)
            rec["campaign"] = c.text_input("N.º de contactos en esta campaña (incluye esta llamada)", "1")
            rec["pdays"] = c.text_input("Días desde el contacto previo (999 = nunca)", "999")
            rec["previous"] = c.text_input("N.º de contactos en campañas previas", "0")
            st.markdown("**Contexto económico del mes de la llamada** (valores de referencia: mayo 2008)")
            e1, e2, e3, e4, e5 = st.columns(5)
            rec["emp.var.rate"] = e1.text_input("Var. del empleo", "1.1")
            rec["cons.price.idx"] = e2.text_input("IPC", "93.994")
            rec["cons.conf.idx"] = e3.text_input("Confianza consumidor", "-36.4")
            rec["euribor3m"] = e4.text_input("Euribor 3m (%)", "4.857")
            rec["nr.employed"] = e5.text_input("N.º empleados (miles)", "5191")
            enviado = st.form_submit_button("Predecir")
        if enviado:
            rec = {k: (v.strip().replace(",", ".") if isinstance(v, str) else v) for k, v in rec.items()}
            errores = validate_record(rec)
            if errores:
                st.error("No se pudo predecir. Corrige estos campos:\n\n" + "\n".join(f"- {e}" for e in errores))
            else:
                r = predecir(pd.DataFrame([rec])).iloc[0]
                k = st.columns(3)
                k[0].metric("Probabilidad de contratar", f"{r['probabilidad de contratar'] * 100:.1f} %")
                k[1].metric("Clase predicha", r["clase predicha"].split(" –")[0])
                k[2].metric("Decil de prioridad", int(r["decil de prioridad (1 = mejor)"]))
                st.write(r["clase predicha"] + f". Tasa promedio de referencia: {info['tasa_base'] * 100:.1f} %.")
    else:
        plantilla = pd.DataFrame([{"age": 35, "job": "admin.", "marital": "married", "education": "university.degree",
                                   "default": "no", "housing": "no", "loan": "no", "contact": "cellular", "month": "may",
                                   "day_of_week": "mon", "campaign": 1, "pdays": 999, "previous": 0, "poutcome": "nonexistent",
                                   "emp.var.rate": 1.1, "cons.price.idx": 93.994, "cons.conf.idx": -36.4,
                                   "euribor3m": 4.857, "nr.employed": 5191}])
        st.download_button("Descargar plantilla CSV", plantilla.to_csv(index=False), "plantilla_clientes.csv", "text/csv")
        up = st.file_uploader("Sube un CSV con las 19 columnas de la plantilla (separador coma)", type="csv")
        if up is not None:
            try:
                d = pd.read_csv(io.BytesIO(up.getvalue()))
            except Exception as e:
                st.error(f"No se pudo leer el archivo como CSV ({type(e).__name__}). Usa la plantilla y separador coma.")
                d = None
            if d is not None:
                falt = [c for c in BASE_COLS if c not in d.columns]
                if falt:
                    st.error("Faltan columnas: " + ", ".join(falt) + ". Descarga la plantilla para ver el formato.")
                elif d.empty:
                    st.error("El archivo no tiene filas.")
                else:
                    filas_err = {i + 1: validate_record(row.to_dict()) for i, row in d.iterrows()}
                    filas_err = {i: e for i, e in filas_err.items() if e}
                    validas = d[[i + 1 not in filas_err for i in range(len(d))]]
                    if filas_err:
                        st.warning(f"{len(filas_err)} fila(s) con errores no se evaluaron:\n\n" +
                                   "\n".join(f"- Fila {i}: {'; '.join(e)}" for i, e in filas_err.items()))
                    if not validas.empty:
                        res = pd.concat([validas.reset_index(drop=True), predecir(validas).reset_index(drop=True)], axis=1)
                        st.dataframe(res.sort_values("probabilidad de contratar", ascending=False), width="stretch")

st.divider()
st.caption("Grupo 6 · José Luna, David Ortega, Eydan Seguel, Erick Acuña, Vicente Leyton · Datos: UCI Bank Marketing (Moro et al., 2014) · "
           "Herramientas: Python, scikit-learn, Streamlit, Plotly.")
