# Pronóstico univariado de consultas semanales de urgencia respiratoria en Chiloé

Capstone Project I y II, Magíster en Ciencia de Datos, Universidad de Las Américas.

**Autores:** Claudio Cárdenas Mansilla y Evelyn Sánchez Cabezas
**Profesor guía:** Javier Contreras · **Profesora co-guía:** Elizabeth Curra

El informe final está en [`docs/Informe_Capstone_II_FINAL.pdf`](docs/Informe_Capstone_II_FINAL.pdf) y la presentación final en [`docs/Presentacion_Capstone_II_Ronda3_final.pptx`](docs/Presentacion_Capstone_II_Ronda3_final.pptx).

## Descripción

El proyecto compara tres modelos univariados de series temporales (SARIMA, ELM y XGBoost) para pronosticar la demanda semanal de consultas de urgencia por causas respiratorias en la red del Servicio de Salud Chiloé, frente a una línea base de mediana histórica por semana. La serie se construyó con los datos abiertos del DEIS (2011-2025, 783 semanas) con una definición de red estable en todo el periodo.

- **Validación:** 2023, entrenando hasta 2022, para elegir el orden de SARIMA y los hiperparámetros.
- **Prueba:** las 105 semanas de 2024 y 2025, en 26 bloques de 4 semanas con ventana expandible.
- **Canales endémicos:** los pronósticos se clasifican en zonas con los canales OPS y de Bortman de cuatro zonas, y la concordancia se mide con el Kappa de Cohen.

## Estructura del repositorio

```
.
├── data/
│   ├── raw/          Extracción del DEIS, calendario estadístico y series de Capstone I
│   ├── processed/    Serie de cobertura constante (análisis principal) y series derivadas
│   └── README.md     Fuente, condiciones de uso y diccionario de variables
├── notebooks/        Análisis en orden de ejecución (ver tabla)
├── scripts/          Filtro del DEIS, construcción de la serie y cifras descriptivas
├── results/
│   ├── figures/      Figuras generadas por los notebooks (prefijo = número del notebook)
│   └── tables/       Tablas generadas por los notebooks (prefijo = número del notebook)
├── docs/             Informe final y presentación
├── requirements.txt
└── README.md
```

## Notebooks

Los notebooks 00 a 07 corresponden a la primera versión de Capstone I, que usaba la serie de cinco hospitales (`URGE_RESP_SEMANA.xlsx`). Desde el notebook 10, el análisis usa la serie de cobertura constante de la red, que es la del informe final.

| Orden | Notebook | Etapa | Qué hace | Secciones del informe |
|---|---|---|---|---|
| 00 | `00_FILTRAR_DEIS_CHILOE.ipynb` | Datos | Filtra los archivos nacionales del DEIS (`UrgenciaAAAA.csv`, no incluidos por tamaño) a los establecimientos de Chiloé | 3.2, 3.3 |
| 01 | `01_CP1_ANALISIS_EDA.ipynb` | Capstone I | Exploración inicial, estacionariedad y quiebres sobre la serie de cinco hospitales | Antecedente |
| 02 | `02_CP1_ANALISIS_CONTRAFAC.ipynb` | Capstone I | Serie contrafactual para el tramo pandémico | Antecedente |
| 03 | `03_CP1_ANALISIS_DUMMY.ipynb` | Capstone I | Variables indicadoras de régimen | Antecedente |
| 04-06 | `04_...` a `06_...` | Capstone I | Primeras versiones de SARIMA, ELM y XGBoost sobre la serie observada, contrafactual y con variables de régimen | Antecedente |
| 07 | `07_CP2_ANALISIS_CANALES_EPIDEMIOLOGICOS.ipynb` | Capstone I | Primera versión de los canales endémicos | Antecedente |
| 08 | `08_PRUEBAS_PANDEMIA.ipynb` | Capstone I | Niveles por periodo, forma estacional, líneas base alternativas y variabilidad de XGBoost según la semilla | Antecedente |
| 09 | `09_CANALES_ENDEMICOS_REFERENCIA.ipynb` | Capstone I | Canales con distintos años de referencia | 4.2.3 |
| 10 | `10_ANALISIS_RED_COBERTURA_CONSTANTE.ipynb` | Etapa 1 | Serie de cobertura constante: quiebres, niveles, estacionalidad, selección de SARIMA con validación en 2024, prueba en 2025, escenarios pospandemia y contrafactual (H3) | 3.4, 4.1.1, 4.1.6 |
| 11 | `11_PRUEBAS_Y_FIGURAS_INFORME.ipynb` | Etapa 1 | Pruebas formales (ADF, KPSS, Ljung-Box, Friedman), control de calidad y figuras de la serie | 3.3, 4.1.1 |
| 12 | `12_PRUEBA_2024.ipynb` | Etapa 2 | 2024 como segundo año de prueba, con validación en 2023 | 3.5 |
| 13 | `13_VALIDACION_2024_2025.ipynb` | Etapa 2 | Prueba conjunta 2024-2025 (26 bloques): desempeño, criterio de éxito y error por bloque | 4.1.2 a 4.1.4 |
| 14 | `14_AJUSTE_HIPERPARAMETROS.ipynb` | Etapa 3 | Búsqueda aleatoria de hiperparámetros de ELM y XGBoost, ACF y PACF | 3.4.4, 4.1.5 |
| 15 | `15_VALIDACION_CANALES.ipynb` | Etapa 4 | Canales 2024-2025: Kappa de referencias, IC bootstrap, alerta binaria, matriz de confusión y Kappa por horizonte | 4.1.7 |
| 16 | `16_BFAST_QUIEBRE_PANDEMIA.ipynb` | Etapa 4 | BFAST en R y en Python para ubicar el quiebre pandémico | 2.3, 4.1.1 |

Las etapas son las de la sección 3.5 del informe.

## Cómo ejecutar

Los notebooks se ejecutaron en Google Colab.

- **En Colab:** subir la carpeta del repositorio a Google Drive y ajustar la ruta de la celda de preparación de cada notebook. Los notebooks 10 a 16 trabajan con rutas relativas a la carpeta del repositorio.
- **En local:** crear un entorno e instalar las dependencias. La celda que monta Drive solo se ejecuta en Colab.

```bash
python -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

- El notebook 16 ejecuta el paquete `bfast` de R mediante `rpy2` y lo instala en Colab. En local requiere R y `rpy2`.
- El archivo `data/raw/deis_chiloe_por_establecimiento.zip` debe descomprimirse en la misma carpeta antes de ejecutar el notebook 11 o los scripts. Se comprimió para respetar el límite de tamaño de GitHub.
- Las semillas aleatorias están fijadas en cada notebook. XGBoost puede variar levemente según la versión de la librería; por eso se reportan 20 semillas.

## Notas de la versión final

- **ELM:** la fase de los términos de Fourier queda desplazada una semana entre el entrenamiento y el pronóstico. Al alinearla, el MAE de ELM cambia en menos de 0,2 % y las conclusiones se mantienen; el informe usa las cifras de la versión ejecutada y lo declara en la sección 4.2.4.
- **Notebook 15:** la versión ejecutada agrupaba la semana 53 de 2025 con el horizonte 4. El código está corregido para excluirla, como en el informe. El detalle está en una nota dentro del notebook.

## Datos

Datos abiertos y agregados del Departamento de Estadísticas e Información de Salud (DEIS), Ministerio de Salud de Chile, sin identificadores personales. Son datos de uso público y se usan con atribución a la fuente. El detalle está en [`data/README.md`](data/README.md).
