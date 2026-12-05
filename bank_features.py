"""Funciones compartidas entre el cuaderno y el dashboard (Grupo 6, Bank Marketing).

El modelo guardado en models/modelo_final.joblib referencia estas funciones,
por eso el archivo debe estar junto a app.py.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

SEED = 6  # número de grupo

CAT_COLS = ["job", "marital", "education", "default", "housing", "loan",
            "contact", "month", "day_of_week", "poutcome"]
NUM_COLS = ["age", "campaign", "pdays", "previous", "emp.var.rate",
            "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed"]
BASE_COLS = NUM_COLS + CAT_COLS

# Variables nuevas propuestas con ayuda de IA (requisito 3.4)
NEW_NUM = ["contactado_antes", "contactos_totales", "sin_creditos"]
NEW_CAT = ["grupo_edad"]

CATEGORIES = {
    "job": ["admin.", "blue-collar", "entrepreneur", "housemaid", "management", "retired",
            "self-employed", "services", "student", "technician", "unemployed", "unknown"],
    "marital": ["divorced", "married", "single", "unknown"],
    "education": ["basic.4y", "basic.6y", "basic.9y", "high.school", "illiterate",
                  "professional.course", "university.degree", "unknown"],
    "default": ["no", "yes", "unknown"],
    "housing": ["no", "yes", "unknown"],
    "loan": ["no", "yes", "unknown"],
    "contact": ["cellular", "telephone"],
    "month": ["mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"],
    "day_of_week": ["mon", "tue", "wed", "thu", "fri"],
    "poutcome": ["failure", "nonexistent", "success"],
}


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Crea las 4 variables nuevas. Solo usa datos conocidos antes de la llamada."""
    out = df.copy()
    out["contactado_antes"] = (out["pdays"] != 999).astype(int)
    out["contactos_totales"] = out["campaign"] + out["previous"]
    out["sin_creditos"] = ((out["housing"] == "no") & (out["loan"] == "no")).astype(int)
    out["grupo_edad"] = pd.cut(out["age"], [0, 25, 35, 50, 60, 200],
                               labels=["<=25", "26-35", "36-50", "51-60", ">60"]).astype(str)
    return out


def make_preprocessor(use_new_features: bool = True) -> ColumnTransformer:
    num = NUM_COLS + (NEW_NUM if use_new_features else [])
    cat = CAT_COLS + (NEW_CAT if use_new_features else [])
    return ColumnTransformer([
        ("num", StandardScaler(), num),
        ("cat", OneHotEncoder(handle_unknown="ignore"), cat),
    ])


def make_pipeline(clf, use_new_features: bool = True) -> Pipeline:
    steps = []
    if use_new_features:
        steps.append(("fe", FunctionTransformer(add_features)))
    steps += [("prep", make_preprocessor(use_new_features)), ("clf", clf)]
    return Pipeline(steps)


def validate_record(rec: dict) -> list:
    """Devuelve una lista de errores legibles (vacía si el registro es válido)."""
    errors = []
    rules = {
        "age": (17, 100), "campaign": (1, 60), "previous": (0, 10),
        "emp.var.rate": (-4.0, 2.0), "cons.price.idx": (92.0, 95.0),
        "cons.conf.idx": (-51.0, -26.0), "euribor3m": (0.5, 5.1),
        "nr.employed": (4900.0, 5250.0),
    }
    for col in BASE_COLS:
        v = rec.get(col)
        if v is None or (isinstance(v, float) and np.isnan(v)) or (isinstance(v, str) and v.strip() == ""):
            errors.append(f"Falta el campo '{col}'.")
    for col, (lo, hi) in rules.items():
        v = rec.get(col)
        if v is None or (isinstance(v, str) and v.strip() == ""):
            continue
        try:
            fv = float(v)
        except (TypeError, ValueError):
            errors.append(f"'{col}' debe ser numérico (recibido: {v!r}).")
            continue
        if np.isnan(fv):
            continue
        if not lo <= fv <= hi:
            errors.append(f"'{col}' = {fv} está fuera del rango observado en los datos ({lo} a {hi}).")
    pd_ = rec.get("pdays")
    if pd_ is not None and not (isinstance(pd_, str) and pd_.strip() == ""):
        try:
            p = float(pd_)
            if not (0 <= p <= 30 or p == 999):
                errors.append("'pdays' debe estar entre 0 y 30 días, o ser 999 si el cliente nunca fue contactado.")
        except (TypeError, ValueError):
            errors.append(f"'pdays' debe ser numérico (recibido: {pd_!r}).")
    for col, allowed in CATEGORIES.items():
        v = rec.get(col)
        if v is None or (isinstance(v, str) and v.strip() == ""):
            continue
        if str(v) not in allowed:
            errors.append(f"'{col}' = {v!r} no es válido. Valores permitidos: {', '.join(allowed)}.")
    return errors
