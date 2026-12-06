# Guion del video – Solemne III · Grupo 6 · Bank Marketing

**Duración objetivo: 9:40** (límite 10:00; lo que pase del minuto 10 no se evalúa).
Cada integrante habla **más de 1 minuto** de contenido del proyecto. Graben con el dashboard ya abierto y
el cliente de ejemplo listo (abajo). Lean natural, no palabra por palabra.

| # | Bloque | Quién | Tiempo | Pantalla |
|---|--------|-------|--------|----------|
| 1 | Pregunta, contexto y datos | José Luna | 0:00 – 2:00 | Pestaña 1 del dashboard + Figura 1 del informe |
| 2 | Preparación, modelos y validación | David Ortega | 2:00 – 4:00 | Cuaderno (celdas 15, 21, 25) |
| 3 | Resultados del modelo | Eydan Seguel | 4:00 – 5:15 | Pestaña 2 del dashboard |
| 4 | Revisión con IA, límites y decisión | Vicente Leyton | 5:15 – 6:50 | Tabla 8.3 del informe + advertencia temporal (pestaña 2) |
| 5 | Demo del dashboard | Erick Acuña | 6:50 – 9:40 | Dashboard en vivo (pestañas 1 a 4) |

---

## 1. José Luna (0:00 – 2:00) · Pregunta y datos

> Hola, somos el grupo 6: José Luna, David Ortega, Eydan Seguel, Erick Acuña y Vicente Leyton. Trabajamos con el conjunto
> **Bank Marketing** del repositorio UCI, de Moro, Cortez y Rita. Son 41 mil llamadas reales de un banco
> portugués entre 2008 y 2010, ofreciendo un depósito a plazo. No son datos sintéticos.
>
> El problema es simple: solo el **11 %** de los clientes contactados contrata. Llamar a todos cuesta caro.
> Nuestro usuario es el **jefe de campaña de telemarketing**, que tiene que decidir a quién llamar primero.
>
> Nuestra pregunta es: **¿se puede predecir, antes de llamar, si un cliente va a contratar?** Es un problema
> de clasificación. Antes de experimentar fijamos el criterio de éxito: en el conjunto de prueba, un
> **recall de la clase "sí" de al menos 0,60** —captar al menos 6 de cada 10 contratantes— y una
> **precisión de al menos 0,30**, casi tres veces la tasa base, para que priorizar valga la pena.
>
> Sobre los datos: los faltantes vienen como "unknown", hasta un 21 % en la variable de mora. Había 12
> duplicados y atípicos en el número de llamadas, que mantuvimos porque son reales. En la exploración vimos
> dos cosas clave: quienes tuvieron éxito en una campaña anterior contratan un **65 %**, contra un 9 % de
> los que nunca fueron contactados; y las ventas se concentran cuando el **Euribor está bajo**, o sea, el
> contexto económico pesa mucho.
>
> Trabajamos con una muestra del 80 % estratificada por la variable objetivo, con semilla 6, nuestro número
> de grupo: 32.950 registros, con exactamente la misma proporción de "sí", 11,27 %. Le paso a David.

## 2. David Ortega (2:00 – 4:00) · Preparación y modelado

> Gracias. Lo más importante de la preparación fue **eliminar la variable duración de la llamada**. Es la
> que más predice, pero solo se conoce después de llamar, así que usarla sería fuga de información y el
> modelo no serviría para decidir antes.
>
> Tratamos "unknown" como una categoría propia, codificamos con one-hot y escalamos. Todo eso va dentro de
> un pipeline que se ajusta solo con los datos de entrenamiento. Probamos PCA: se necesitan 13 componentes
> para el 80 % de varianza, pero no lo usamos porque perderíamos la interpretación y los árboles no lo necesitan.
>
> Con ayuda de IA creamos cuatro variables nuevas: si el cliente fue contactado antes, el total de
> contactos, si no tiene créditos y el grupo de edad. Las medimos con validación cruzada y **no mejoraron**
> la métrica: 0,463 contra 0,463 de PR-AUC. Lo reportamos tal cual; las dejamos porque ayudan a interpretar.
>
> Partimos 70/30 estratificado. La línea base es un **árbol de profundidad 3**. El modelo alternativo es un
> **bosque aleatorio**, con una grilla de 12 combinaciones evaluada con validación cruzada de 5 particiones,
> solo en entrenamiento. El umbral de decisión también lo elegimos con predicciones fuera de pliegue del
> entrenamiento. El conjunto de prueba lo tocamos **una sola vez**, al final. Le paso a Eydan.

## 3. Eydan Seguel (4:00 – 5:15) · Resultados del modelo

> En la prueba, el bosque aleatorio obtuvo **recall 0,62 y precisión 0,42**, así que **cumple el criterio**.
> El árbol tenía recall parecido pero precisión 0,38. El bosque llama a menos clientes, 16,5 % contra 18 %,
> y acierta más; su PR-AUC sube de 0,37 a 0,48, y con bootstrap esa mejora es positiva con 95 % de confianza.
> Por eso elegimos el bosque.
>
> ¿Qué explica el modelo? Las variables más importantes son si el cliente fue contactado hace poco, el
> Euribor, el número de empleados del país y el tipo de contacto. O sea, aprende mucho **cuándo** se vende,
> no solo **a quién**. Y en la práctica: si ordenamos la lista por la probabilidad del modelo, el 20 % de
> clientes mejor puntuado concentra el **66 %** de los contratantes, unas 3,3 veces más que llamar al azar.
> Le paso a Vicente.

## 4. Vicente Leyton (5:15 – 6:50) · Revisión con IA, límites y decisión

> Para revisar el trabajo le pedimos a una IA, GPT-6.1, que criticara el proyecto. Su observación más grave fue que la
> partición aleatoria mezcla años, y nuestro uso real es una campaña futura. La **aceptamos**: agregamos una
> validación temporal, entrenando con meses anteriores y probando con los siguientes. Ahí el desempeño
> **cae bastante**: el ROC-AUC baja a entre 0,41 y 0,73, y la tasa de contratación cambia de 5 % a 31 %
> entre períodos. Por eso marcamos el criterio temporal como "parcialmente cumplido". También agregamos
> intervalos de confianza y rechazamos, con evidencia, otras dos observaciones.
>
> Las limitaciones principales: datos de una crisis de 2008 a 2010, más de la mitad de las llamadas
> priorizadas igual no venden, y el modelo muestra asociaciones, no causas.
>
> ¿Qué decisión informa? Le sirve al jefe de campaña para **ordenar la lista de llamadas**, no para dejar
> clientes fuera. Pero antes de usarlo el banco debería reentrenarlo con datos recientes y hacer un
> **piloto A/B**: mitad de la cartera con la lista ordenada y mitad con el orden habitual. Le paso a Erick
> para la demo.

## 5. Erick Acuña (6:50 – 9:40) · Demo del dashboard

**Pestaña 1 (15 s)** – mostrar el hallazgo.
> Este es nuestro dashboard en Streamlit. Aquí está el contexto, la fuente y el hallazgo principal: si
> ordenamos a los clientes por la probabilidad del modelo, **el 20 % mejor puntuado concentra el 66 % de
> los contratantes**.

**Pestaña 2 (45 s)** – mover el umbral.
> Aquí están las métricas del modelo en prueba, iguales a las del cuaderno. Este control es el umbral.
> *(Mover a 0,30.)* Si lo bajo, llamamos a más gente: el recall sube a 0,86, pero la precisión cae a 0,18
> y el aviso se pone amarillo porque ya no cumple el criterio. *(Volver a ~0,52.)* Con el umbral oficial,
> la matriz de confusión muestra 689 contratantes bien detectados y 941 llamadas que no venden.
> Abajo está la curva de ganancia y una advertencia con la validación temporal.

**Pestaña 3 (35 s)** – controles de exploración.
> Aquí el jefe de campaña explora segmentos. *(Elegir "Resultado campaña anterior".)* Los que tuvieron éxito
> antes contratan cerca de 65 %. *(Quitar "telephone" del tipo de contacto.)* Al filtrar solo celulares,
> cambia el gráfico y la tasa promedio. *(Cambiar a "Mes de contacto".)* Marzo, septiembre, octubre y
> diciembre convierten mucho más que mayo.

**Pestaña 4 (50 s)** – registro nuevo y error.
> Ahora evaluamos un cliente nuevo. Jubilado de 62 años, contactado hace 6 días con éxito en la campaña
> anterior, llamado en octubre con Euribor bajo. *(Cargar valores del cliente A y Predecir.)* El modelo da
> alrededor de **92 %**: llamar con prioridad, decil 1.
> Si borro la edad y escribo letras en el Euribor *(hacerlo y Predecir)*, la app no se cae: explica qué
> campo falta y cuál debe ser numérico. También se puede subir un CSV; las filas con errores se informan y
> las válidas se evalúan. *(Opcional si sobra tiempo: subir `demo/clientes_demo.csv`.)*

**Cierre (10 s)**
> En resumen: un modelo que ordena la lista de llamadas, con sus límites a la vista y listo para un piloto. Gracias.

---

## Cliente A para la demo (pestaña 4, formulario)

| Campo | Valor | Campo | Valor |
|---|---|---|---|
| Edad | 62 | Resultado campaña anterior | success |
| Ocupación | retired | N.º contactos esta campaña | 1 |
| Estado civil | married | Días desde contacto previo | 6 |
| Educación | university.degree | Contactos previos | 1 |
| Mora / Hipotecario / Consumo | no / no / no | Var. empleo | -3.4 |
| Tipo de contacto | cellular | IPC | 92.431 |
| Mes / Día | oct / tue | Confianza consumidor | -26.9 |
| | | Euribor 3m | 0.739 |
| | | N.º empleados | 5017.5 |

Resultado esperado: probabilidad ≈ 91,6 %, clase SÍ. Con los valores por defecto del formulario
(cliente de mayo 2008) da ≈ 26,7 %, clase NO, decil 7.

## Checklist antes de grabar
- [ ] URL pública abierta y cargada (la primera carga en Streamlit Cloud puede tardar ~1 min si estaba dormida).
- [ ] Cronómetro: si a las 4:10 no ha empezado Eydan, acortar la parte de PCA y variables nuevas; Erick debe partir antes de 7:00.
- [ ] La demo **tiene que** mostrar: un control cambiando gráficos, la interpretación de un gráfico y el ingreso de un registro nuevo.
- [ ] Subir el video con enlace accesible sin pedir permisos (YouTube oculto o Drive "cualquiera con el enlace").
