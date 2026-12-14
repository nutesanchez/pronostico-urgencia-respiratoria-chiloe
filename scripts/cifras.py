"""
Cifras descriptivas y conciliación de fuentes de datos.

Objetivo: que todas las cifras que aparecen en el informe (total de consultas,
número de semanas, mediana, rango, porcentaje pediátrico, totales anuales)
salgan de un único script, y poder comparar dos archivos de datos para
explicar diferencias entre ellos.

Uso
---
1) Resumen de la serie que se modela (genera las cifras del informe):

    python scripts/cifras.py resumen data/raw/URGE_RESP_SEMANA.xlsx

2) Comparar la serie modelada con otro archivo (por ejemplo, el que dio
   737.199 consultas). El segundo archivo puede ser otra serie semanal o la
   descarga DEIS por establecimiento:

    python scripts/cifras.py comparar data/raw/URGE_RESP_SEMANA.xlsx OTRO_ARCHIVO.xlsx \
        --b-anio ANIO --b-total Total_Consultas --b-estab NEstablecimiento

   Si el segundo archivo trae una columna de establecimiento (--b-estab),
   además se genera una tabla establecimiento x año, que permite ver si hay
   establecimientos que aparecen, desaparecen o cambian de código entre años.

Las tablas de salida se guardan en results/tables/.
"""

import argparse
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "results" / "tables"


def leer(ruta, hoja=None):
    ruta = Path(ruta)
    if ruta.suffix.lower() in (".csv", ".txt"):
        # Los CSV del DEIS suelen venir separados por ';'
        return pd.read_csv(ruta, sep=None, engine="python")
    return pd.read_excel(ruta, sheet_name=hoja or 0)


def resumen(ruta, col_anio="ANIO", col_semana="SEMANA",
            col_total="Total_Consultas", col_ped="Urgencia_Pediatrica"):
    df = leer(ruta)
    faltan = [c for c in (col_anio, col_semana, col_total) if c not in df.columns]
    if faltan:
        sys.exit(f"Faltan columnas {faltan}. Columnas disponibles: {list(df.columns)}")

    total = df[col_total]
    sem53 = df[df[col_semana] == 53]
    lineas = {
        "Archivo": Path(ruta).name,
        "Semanas en el archivo": len(df),
        "Semanas 53 (años)": f"{len(sem53)} ({', '.join(map(str, sem53[col_anio].tolist()))})",
        "Semanas sin contar las 53": int((df[col_semana] != 53).sum()),
        "Periodo": f"{df[col_anio].min()}-{df[col_anio].max()}",
        "Total de consultas": int(total.sum()),
        "Mediana semanal": float(total.median()),
        "Mínimo semanal": int(total.min()),
        "Máximo semanal": int(total.max()),
    }
    if col_ped in df.columns:
        ped = int(df[col_ped].sum())
        lineas["Urgencia pediátrica"] = f"{ped} ({100 * ped / total.sum():.1f}%)"

    print("\n=== CIFRAS PARA EL INFORME ===")
    for k, v in lineas.items():
        print(f"{k:28s} {v}")

    # Duplicados y continuidad
    dup = df.duplicated([col_anio, col_semana]).sum()
    print(f"{'Pares año-semana duplicados':28s} {dup}")

    anual = (df.groupby(col_anio)
               .agg(total=(col_total, "sum"), semanas=(col_total, "size"),
                    mediana_semanal=(col_total, "median"))
               .reset_index())
    print("\n=== TOTALES ANUALES ===")
    print(anual.to_string(index=False))

    SALIDA.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(list(lineas.items()), columns=["indicador", "valor"]).to_csv(
        SALIDA / "cifras_informe.csv", index=False)
    anual.to_csv(SALIDA / "totales_anuales.csv", index=False)
    print(f"\nTablas guardadas en {SALIDA}")


def comparar(ruta_a, ruta_b, b_anio, b_total, b_estab=None, b_hoja=None,
             a_anio="ANIO", a_total="Total_Consultas"):
    a = leer(ruta_a)
    b = leer(ruta_b, b_hoja)
    for col in [b_anio, b_total] + ([b_estab] if b_estab else []):
        if col not in b.columns:
            sys.exit(f"La columna '{col}' no está en {ruta_b}. "
                     f"Columnas disponibles: {list(b.columns)}")

    ta = a.groupby(a_anio)[a_total].sum().rename("A_serie_modelada")
    tb = b.groupby(b_anio)[b_total].sum().rename("B_otro_archivo")
    comp = pd.concat([ta, tb], axis=1).fillna(0).astype(int)
    comp["diferencia_B_menos_A"] = comp["B_otro_archivo"] - comp["A_serie_modelada"]
    comp["razon_B_sobre_A"] = (comp["B_otro_archivo"] / comp["A_serie_modelada"]).round(2)
    comp.index.name = "anio"

    print("\n=== COMPARACIÓN DE TOTALES ANUALES ===")
    print(comp.to_string())
    print(f"\nTotal A: {comp['A_serie_modelada'].sum():,}   "
          f"Total B: {comp['B_otro_archivo'].sum():,}")
    print("Lectura: si la razón B/A es parecida todos los años, B incluye más "
          "establecimientos o causas de forma estable. Si cambia por periodo "
          "(por ejemplo, ~2 antes de 2020 y ~1 después), hay un cambio de "
          "cobertura o de códigos de establecimiento en algún momento.")

    SALIDA.mkdir(parents=True, exist_ok=True)
    comp.to_csv(SALIDA / "comparacion_totales_anuales.csv")

    if b_estab:
        pivote = (b.pivot_table(index=b_estab, columns=b_anio, values=b_total,
                                aggfunc="sum", fill_value=0)
                    .astype(int))
        anios = pivote.columns
        presencia = pivote.gt(0)
        pivote.insert(0, "primer_anio", presencia.idxmax(axis=1).where(presencia.any(axis=1)))
        pivote.insert(1, "ultimo_anio", presencia.iloc[:, ::-1].idxmax(axis=1).where(presencia.any(axis=1)))
        pivote = pivote.sort_values(["primer_anio", "ultimo_anio"])
        print("\n=== ESTABLECIMIENTOS EN B: PRIMER Y ÚLTIMO AÑO CON DATOS ===")
        print(pivote[["primer_anio", "ultimo_anio"]].to_string())
        print("\nEstablecimientos que empiezan o terminan a mitad del periodo "
              f"({anios.min()}-{anios.max()}) son los primeros sospechosos de "
              "explicar la diferencia de nivel.")
        pivote.to_csv(SALIDA / "establecimiento_por_anio.csv")

    print(f"\nTablas guardadas en {SALIDA}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("resumen", help="Cifras descriptivas de la serie modelada")
    r.add_argument("archivo")

    c = sub.add_parser("comparar", help="Comparar la serie modelada con otro archivo")
    c.add_argument("archivo_a", help="Serie modelada (URGE_RESP_SEMANA.xlsx)")
    c.add_argument("archivo_b", help="Archivo a contrastar (xlsx o csv)")
    c.add_argument("--b-anio", required=True, help="Columna de año en B")
    c.add_argument("--b-total", required=True, help="Columna de total de consultas en B")
    c.add_argument("--b-estab", help="Columna de establecimiento en B (opcional)")
    c.add_argument("--b-hoja", help="Hoja del Excel B (opcional)")

    args = p.parse_args()
    if args.cmd == "resumen":
        resumen(args.archivo)
    else:
        comparar(args.archivo_a, args.archivo_b, args.b_anio, args.b_total,
                 args.b_estab, args.b_hoja)


if __name__ == "__main__":
    main()
