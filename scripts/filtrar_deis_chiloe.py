# =============================================================================
# Filtrar la descarga nacional del DEIS (UrgenciaAAAA.csv) a los establecimientos
# de Chiloé y agregarla por establecimiento, causa, año y semana.
#
# Pensado para Google Colab, con los CSV en Google Drive. Pegar en una celda.
# Resultado: un CSV pequeño (pocos MB) para conciliar las cifras del informe.
#
# PASO 0: si la carpeta está en "Compartido conmigo", abrirla en Drive y usar
#         "Organizar > Añadir acceso directo" a "Mi unidad". Así Colab la ve.
# PASO 1: ajustar CARPETA. Correr con SOLO_REVISAR = True (rápido): muestra las
#         columnas y unas filas para verificar que se detectan bien.
# PASO 2: cambiar a SOLO_REVISAR = False y correr de nuevo (puede tardar
#         varios minutos por archivo).
# =============================================================================

import glob
import os
import re

import pandas as pd

try:
    from google.colab import drive
    drive.mount("/content/drive")
except ImportError:
    pass

# ---- Configuración ---------------------------------------------------------
CARPETA = "/content/drive/MyDrive/data_tesis_2011-2025"   # <- AJUSTAR
SALIDA = "/content/drive/MyDrive/deis_chiloe_por_establecimiento.csv"
SOLO_REVISAR = True
ANIOS = range(2011, 2026)

# Códigos de los 13 establecimientos de la serie
CODIGOS = {"33-150", "33-155", "33-160", "33-165", "33-170", "33-900",
           "201067", "202211", "33-911", "33-912", "33-913", "33-914", "33-915"}

# Además se conservan establecimientos cuyo nombre menciona una comuna de
# Chiloé, para detectar códigos antiguos o establecimientos que no están
# en la lista (pueden explicar diferencias con otras extracciones).
COMUNAS = re.compile(r"castro|ancud|achao|quinchao|quell[oó]n|queil[eé]n|quemchi|"
                     r"chonchi|dalcahue|puqueld[oó]n|chacao|curaco|chilo[eé]",
                     re.IGNORECASE)

# Si la detección automática falla, escribir aquí el nombre exacto de la columna
COLUMNAS_MANUALES = {"codigo": None, "nombre": None, "causa": None,
                     "total": None, "semana": None}
# ---------------------------------------------------------------------------


def formato(ruta):
    """Detecta codificación y separador mirando el comienzo del archivo."""
    with open(ruta, "rb") as f:
        inicio = f.read(2_000_000)
    try:
        inicio.decode("utf-8")
        enc = "utf-8"
    except UnicodeDecodeError:
        enc = "latin-1"
    primera = inicio.split(b"\n", 1)[0].decode(enc, errors="replace")
    sep = ";" if primera.count(";") > primera.count(",") else ","
    return enc, sep


def leer(ruta, **kw):
    """Lee un CSV del DEIS con el motor rápido de pandas."""
    enc, sep = formato(ruta)
    return pd.read_csv(ruta, sep=sep, encoding=enc, encoding_errors="replace",
                       low_memory=False, **kw)


def detectar(columnas):
    """Busca las columnas por palabras clave (sin distinguir mayúsculas)."""
    low = {c.lower(): c for c in columnas}

    def buscar(*claves, excluir=()):
        for clave in claves:
            for cl, c in low.items():
                if clave in cl and not any(e in cl for e in excluir):
                    return c
        return None

    det = {
        "codigo": buscar("idestablecimiento", "codigo", "código", "id_estab"),
        "nombre": buscar("nestablecimiento", "nombreestablecimiento", "establecimiento",
                         excluir=("id", "tipo", "codigo", "código")),
        "causa": buscar("glosacausa", "causa", excluir=("id",)),
        "total": buscar("total"),
        "semana": buscar("semana"),
    }
    det.update({k: v for k, v in COLUMNAS_MANUALES.items() if v})
    return det


archivos = sorted(glob.glob(os.path.join(CARPETA, "Urgencia*.csv")))
print(f"Archivos encontrados: {len(archivos)}")
for a in archivos:
    print("  ", os.path.basename(a))

if SOLO_REVISAR:
    muestra = leer(archivos[-1], nrows=5)
    print("\nColumnas del archivo:", list(muestra.columns))
    print("\nPrimeras filas:")
    print(muestra.to_string())
    print("\nColumnas detectadas:", detectar(muestra.columns))
    print("\nSi alguna detección es incorrecta o None, completar COLUMNAS_MANUALES.")
else:
    partes = []
    for ruta in archivos:
        m = re.search(r"(\d{4})", os.path.basename(ruta))
        anio = int(m.group(1)) if m else None
        if anio not in ANIOS:
            continue
        cab = leer(ruta, nrows=5)
        col = detectar(cab.columns)
        faltan = [k for k, v in col.items() if v is None]
        if faltan:
            raise ValueError(f"{os.path.basename(ruta)}: no se detectaron {faltan}. "
                             f"Columnas: {list(cab.columns)}")
        # Columnas de grupos etarios, si existen, también se agregan
        num_extra = [c for c in cab.columns
                     if re.search(r"menor|de_?\d|\d+_?a_?\d+|65|mas|más", c, re.IGNORECASE)
                     and c != col["total"]]
        usar = list(dict.fromkeys([col["codigo"], col["nombre"], col["causa"],
                                   col["total"], col["semana"], *num_extra]))
        print(f"Procesando {os.path.basename(ruta)} ...", end=" ")
        n_filas = 0
        for trozo in leer(ruta, usecols=usar, chunksize=500_000, dtype=str):
            n_filas += len(trozo)
            cod = trozo[col["codigo"]].astype(str).str.strip()
            nom = trozo[col["nombre"]].astype(str)
            sel = trozo[cod.isin(CODIGOS) | nom.str.contains(COMUNAS, na=False)].copy()
            if sel.empty:
                continue
            for c in [col["total"], *num_extra]:
                sel[c] = pd.to_numeric(sel[c].str.replace(".", "", regex=False)
                                              .str.replace(",", ".", regex=False),
                                       errors="coerce")
            sel["anio_archivo"] = anio
            partes.append(sel)
        print(f"{n_filas:,} filas leídas")

    datos = pd.concat(partes, ignore_index=True)
    claves = [col["codigo"], col["nombre"], col["causa"], "anio_archivo", col["semana"]]
    numericas = [c for c in datos.columns if c not in claves]
    agregado = datos.groupby(claves, dropna=False)[numericas].sum().reset_index()
    agregado.to_csv(SALIDA, index=False, encoding="utf-8")
    print(f"\nGuardado: {SALIDA} | {len(agregado):,} filas | "
          f"{os.path.getsize(SALIDA) / 1e6:.1f} MB")
    print("\nEstablecimientos encontrados:")
    print(agregado.groupby([col["codigo"], col["nombre"]])["anio_archivo"]
                  .agg(["min", "max"]).to_string())
