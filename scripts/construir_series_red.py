"""
Construye series semanales de consultas de urgencia respiratoria de la red de
Chiloé a partir de la extracción DEIS por establecimiento (notebook 00).

Uso:
    python scripts/construir_series_red.py data/raw/deis_chiloe_por_establecimiento.csv

Definición de consulta respiratoria: suma de las subcausas respiratorias de la
Sección 1 del registro de urgencia (IRA alta, influenza, neumonía,
bronquitis/bronquiolitis, crisis obstructiva bronquial y otra causa
respiratoria). Esta suma coincide con el total "sistema respiratorio" de cada
año y no depende de cómo cambió el nombre de ese total entre años.

El código 22-802 (SAPU Gil de Castro) pertenece al Servicio de Salud Valdivia.
La búsqueda por nombre de comuna del notebook 00 lo captura por la palabra
"Castro"; aquí se excluye.

Salidas (data/processed/ y results/tables/):
    serie_red_sin_sapu_castro.csv  red de urgencia de Chiloé, cobertura constante
    conciliacion_series.csv        totales anuales de cada serie vs la serie modelada
    red_por_establecimiento.csv    consultas respiratorias por establecimiento y año
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SUBCAUSAS = r"^(?:IRA ALTA|INFLUENZA|NEUMON|BRONQUITIS|CRISIS OBSTRUCTIVA|OTRA CAUSA RESPIRATORIA)"
HOSPITALES = {"33-150", "33-155", "33-160", "33-165", "33-170"}
FUERA_DE_CHILOE = {"22-802"}  # SAPU Gil de Castro, Servicio de Salud Valdivia


def main(ruta):
    d = pd.read_csv(ruta, dtype={"codigo": str})
    d["codigo"] = d["codigo"].str.strip()          # algunos años traen "33-150 " con espacio
    d = d[~d["codigo"].isin(FUERA_DE_CHILOE)]
    causa = d["causa"].astype(str).str.strip().str.upper()
    r = d[causa.str.contains(SUBCAUSAS, regex=True)].copy()
    # En el archivo 2021 las fechas no se pudieron leer y se usó la semana del archivo:
    # su "semana 53" son los primeros días de enero de 2021, que pertenecen a la semana 53 de 2020.
    r.loc[(r["ANIO"] == 2021) & (r["SEMANA"] == 53), "ANIO"] = 2020

    cal = pd.read_excel(RAIZ / "data" / "raw" / "CALENDARIO_ESTADISTICO_2008-2026.xlsx")
    cal.columns = ["FECHA_INICIAL", "ANIO", "SEMANA"]
    cal = cal[cal["ANIO"].between(2011, 2025)]

    def serie(filas):
        s = filas.groupby(["ANIO", "SEMANA"])["Total"].sum().rename("Total_Consultas")
        out = cal.merge(s, on=["ANIO", "SEMANA"], how="left").fillna({"Total_Consultas": 0})
        out["Total_Consultas"] = out["Total_Consultas"].astype(int)
        return out

    red = serie(r)
    hospitales = serie(r[r["codigo"].isin(HOSPITALES)])

    proc = RAIZ / "data" / "processed"
    tablas = RAIZ / "results" / "tables"
    red.to_csv(proc / "serie_red_sin_sapu_castro.csv", index=False)

    modelada = pd.read_excel(RAIZ / "data" / "raw" / "URGE_RESP_SEMANA.xlsx").groupby("ANIO")["Total_Consultas"].sum()
    conc = pd.DataFrame({
        "Serie modelada (URGE_RESP_SEMANA)": modelada,
        "Solo 5 hospitales": hospitales.groupby("ANIO")["Total_Consultas"].sum(),
        "Red de urgencia de Chiloé (cobertura constante)": red.groupby("ANIO")["Total_Consultas"].sum(),
    }).astype(int)
    conc.loc["Total"] = conc.sum()
    conc.to_csv(tablas / "conciliacion_series.csv")

    nombres = r.groupby("codigo")["nombre"].agg(lambda x: x.str.strip().mode().iloc[-1])
    pivote = r.pivot_table(index="codigo", columns="ANIO", values="Total", aggfunc="sum", fill_value=0).astype(int)
    pivote.insert(0, "nombre", nombres)
    pivote.to_csv(tablas / "red_por_establecimiento.csv")

    print(conc.to_string())
    print(f"\nSemanas: {len(red)} (calendario 2011-2025)")


if __name__ == "__main__":
    main(sys.argv[1])
