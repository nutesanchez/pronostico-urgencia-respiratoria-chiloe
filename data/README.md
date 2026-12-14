# Datos

## Fuente

Atenciones de urgencia por causas respiratorias por semana epidemiológica, Departamento de Estadísticas e Información de Salud (DEIS), Ministerio de Salud de Chile, publicadas en la sección de datos abiertos del sitio web del DEIS (https://deis.minsal.cl/#datosabiertos). Los datos se agregaron por semana estadística para los establecimientos de urgencia de la red del Servicio de Salud Chiloé.

- **Condiciones de uso:** datos abiertos de uso público, con atribución al Ministerio de Salud y al DEIS.
- **Privacidad:** conteos agregados por semana, sin identificadores personales directos.

## Archivos

| Archivo | Descripción | Filas |
|---|---|---|
| `raw/URGE_RESP_SEMANA.xlsx` | Serie de cinco hospitales usada en la primera versión de Capstone I (notebooks 01 a 09) | 783 |
| `raw/URG_RESPI_TESIS_FINAL_METADATA.xlsx` | Misma serie (hoja `Data`) y diccionario de variables (hoja `Metadata`) | 783 |
| `processed/df_contrafactual.xlsx` | Serie original más la columna `Total_Consultas_Contrafactual`, que reemplaza el tramo semana 14/2020 a semana 15/2022 (107 semanas) por valores estimados. Solo para análisis de sensibilidad. | 783 |
| `processed/df_dummy_variables.xlsx` | Serie original más cuatro variables indicadoras de régimen (`Regimen_Regimen_1` a `Regimen_Regimen_4`) | 783 |
| `raw/deis_chiloe_por_establecimiento.zip` | Extracción DEIS de Chiloé por establecimiento, causa, año y semana estadística, generada con el notebook 00 a partir de los archivos nacionales `UrgenciaAAAA.csv`. Comprimida por tamaño: descomprimir para obtener el CSV | 280.436 |
| `processed/serie_red_sin_sapu_castro.csv` | Serie semanal de consultas respiratorias de la red de urgencia de Chiloé con cobertura constante (`scripts/construir_series_red.py`). Es la serie del análisis principal del informe final. Excluye el código 22-802 (SAPU Gil de Castro), que pertenece al Servicio de Salud Valdivia: la búsqueda por nombre de comuna del notebook 00 lo capturó por la palabra "Castro" | 783 |
| `raw/CALENDARIO_ESTADISTICO_2008-2026.xlsx` | Calendario estadístico DEIS: fecha de inicio de cada semana (domingo), 2008 a 2026 | 992 |
| `raw/ESTABLECIMIENTOS_INCLUIDOS.xlsx` | Establecimientos que componen la serie, con código DEIS y tipo | 13 |

La serie tiene 783 semanas: 780 semanas regulares y 3 semanas 53 (2014, 2020 y 2025), que se conservan como observaciones independientes. Se validó contra el calendario estadístico DEIS: la serie contiene todas las semanas del calendario entre 2011 y 2025, sin faltantes, y la `FECHA_INICIAL` de cada semana coincide con la del calendario. Los años con semana 53 del calendario son los mismos de la serie.

## Establecimientos incluidos

La tabla muestra los códigos vigentes. Hasta 2019, las urgencias rurales se registran con el código de su CESFAM o posta (33-340, 33-345, 33-350, 33-355 y 33-486), que también se incluyen en la serie; el detalle está en la Tabla C.1 del informe.

| Código DEIS | Establecimiento | Tipo |
|---|---|---|
| 33-150 | Hospital de Castro | Hospital |
| 33-155 | Hospital de Ancud | Hospital |
| 33-160 | Hospital de Achao | Hospital |
| 33-165 | Hospital de Quellón | Hospital |
| 33-170 | Hospital de Queilén | Hospital |
| 33-900 | SAR Castro | SAR |
| 201067 | SAR Ancud | SAR |
| 202211 | SAPU Dalcahue | SAPU |
| 33-911 | SUR Quemchi | SUR |
| 33-912 | SUR Chonchi | SUR |
| 33-913 | SUR Dalcahue | SUR |
| 33-914 | SUR Puqueldón | SUR |
| 33-915 | SUR Chacao | SUR |

SAR: Servicio de Atención Primaria de Urgencia de Alta Resolución. SAPU: Servicio de Atención Primaria de Urgencia. SUR: Servicio de Urgencia Rural.

## Diccionario de variables

| Variable | Descripción |
|---|---|
| `ANIO` | Año |
| `SEMANA` | Semana epidemiológica (1 a 53) |
| `Total_Consultas` | Total de consultas de urgencia respiratoria (variable que se pronostica) |
| `Menores_1_anio` | Consultas de menores de 1 año |
| `1_4_anios` | Consultas de 1 a 4 años |
| `5_14_anios` | Consultas de 5 a 14 años |
| `15_64_anios` | Consultas de 15 a 64 años |
| `65_anios_y_mas` | Consultas de 65 años y más |
| `Urgencia_Pediatrica` | Consultas pediátricas (0 a 14 años) |
| `FECHA_INICIAL` | Fecha del primer día de la semana epidemiológica |
| `Indice` | Índice correlativo de la semana |

Los cinco grupos etarios suman exactamente `Total_Consultas` en todas las semanas.

## Regímenes (`df_dummy_variables.xlsx`)

| Variable | Desde | Hasta | Semanas |
|---|---|---|---|
| `Regimen_Regimen_1` | sem. 1/2011 | sem. 52/2013 | 156 |
| `Regimen_Regimen_2` | sem. 1/2014 | sem. 13/2020 | 326 |
| `Regimen_Regimen_3` | sem. 14/2020 | sem. 15/2022 | 107 |
| `Regimen_Regimen_4` | sem. 16/2022 | sem. 53/2025 | 194 |
