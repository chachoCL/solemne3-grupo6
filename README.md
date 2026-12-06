# Solemne III · Bank Marketing · Grupo 6

Dashboard interactivo (Streamlit + Plotly) que ayuda al **jefe de campaña de telemarketing** a decidir
a qué clientes llamar primero para ofrecer un depósito a plazo. Modelo: bosque aleatorio, comparado con
un árbol de profundidad 3 como línea base. Semilla aleatoria = 6 (número de grupo).

Integrantes: José Luna, David Ortega, Eydan Seguel, Erick Acuña, Vicente Leyton.

**Dashboard publicado:** https://solemne3-grupo6git-nfxi4hphaekuqlrczwj6db.streamlit.app/

**Video de la presentación:** https://youtu.be/Itls4LZD1vo  
**Parte de Erick (audio arreglado):** https://youtu.be/2r0Yf1PA6VM

## Estructura

```
app.py                         dashboard (Streamlit)
bank_features.py               variables nuevas, preprocesamiento y validación (compartido con el cuaderno)
notebooks/Cuaderno1_BankMarketing_G6.ipynb   cuaderno CRISP-DM ejecutado, con salidas
data/bank-additional-full.csv  datos originales de UCI (41.188 registros)
data/muestra_grupo6.csv        muestra de trabajo (80 % estratificada por y, semilla 6)
models/modelo_final.joblib     modelo entrenado
models/metricas.json           métricas de prueba, umbral y tablas que usa el dashboard
models/predicciones_prueba.csv probabilidades del conjunto de prueba (para el control de umbral)
requirements.txt               dependencias
build/                         fuente del cuaderno, generador del informe y consulta/respuesta de la IA
demo/clientes_demo.csv         CSV de prueba (incluye 2 filas inválidas para mostrar el manejo de errores)
capturas/                      capturas del dashboard funcionando
entrega/                       informe (PDF/DOCX) y guion del video
```

## Ejecutar el dashboard localmente

Requiere Python 3.10–3.12.

```bash
git clone https://github.com/chachoCL/solemne3-grupo6.git
cd solemne3-grupo6
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Se abre en http://localhost:8501. Con `uv`: `uv run --no-project --with-requirements requirements.txt streamlit run app.py`.

Si la versión de scikit-learn instalada no puede abrir `modelo_final.joblib`, la app reentrena el modelo
al iniciar con los mismos hiperparámetros y la misma semilla (lo avisa en la pestaña 4).

## Reproducir el cuaderno

```bash
pip install -r requirements.txt nbformat nbconvert ipykernel matplotlib
python build/build_notebook.py     # regenera y ejecuta el cuaderno de principio a fin (~5-10 min)
```

## Publicar en Streamlit Community Cloud

1. Subir esta carpeta a un repositorio **público** de GitHub.
2. En https://share.streamlit.io → *Create app* → elegir el repositorio, rama `main`, archivo `app.py`.
3. En *Advanced settings* elegir Python 3.12. Desplegar y copiar la URL pública en la portada del informe.

## Datos

Moro, S., Cortez, P. y Rita, P. (2014). A data-driven approach to predict the success of bank telemarketing.
*Decision Support Systems*, 62, 22–31. UCI: https://archive.ics.uci.edu/dataset/222/bank+marketing (DOI 10.24432/C5K306).
