"""
Cliente para la API SDMX del SIMEL-INE Chile.
https://www.ine.gob.cl/simel/guia-de-uso

Uso:
    from simel_client import SIMELClient
    client = SIMELClient()
    df = client.get("DF_HRS_TNR_SEXO")
"""
import requests
import pandas as pd
import io
import time
from typing import Optional


BASE_URL = "https://sdmx.ine.gob.cl/rest/data"
AGENCY = "CL01"
VERSION = "1.0"

LABELS_SEXO = {"M": "Hombres", "F": "Mujeres", "_T": "Total", "AS": "Ambos sexos", "_X": "No clasificado"}
LABELS_EDU = {
    "CINE97_1": "Básica o menos",
    "CINE97_2": "Media",
    "CINE97_4": "Técnica superior",
    "CINE97_5": "Universitaria",
    "CINE97_U": "Posgrado",
    "CINE97_X0": "Sin educación formal",
    "_T": "Total",
}
LABELS_REGION = {
    "01": "Tarapacá", "02": "Antofagasta", "03": "Atacama", "04": "Coquimbo",
    "05": "Valparaíso", "06": "O'Higgins", "07": "Maule", "08": "Biobío",
    "09": "Araucanía", "10": "Los Lagos", "11": "Aysén", "12": "Magallanes",
    "13": "Metropolitana", "14": "Los Ríos", "15": "Arica y Parinacota",
    "16": "Ñuble", "_T": "Nacional",
}


class SIMELClient:
    """Cliente liviano para la API SDMX del SIMEL-INE."""

    def __init__(self, delay: float = 0.5):
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/vnd.sdmx.data+csv"})

    def get(self, dataflow_id: str, clean: bool = True) -> pd.DataFrame:
        """
        Descarga un dataset del SIMEL y retorna un DataFrame limpio.

        Args:
            dataflow_id: ID del dataflow, ej. "DF_HRS_TNR_SEXO"
            clean: Si True, elimina columnas técnicas y traduce códigos comunes
        """
        url = f"{BASE_URL}/{AGENCY},{dataflow_id},{VERSION}?format=csv"
        resp = self.session.get(url, timeout=30)
        resp.raise_for_status()
        time.sleep(self.delay)

        df = pd.read_csv(io.StringIO(resp.text))

        if clean:
            df = self._clean(df)

        df.attrs["dataflow_id"] = dataflow_id
        return df

    def get_multiple(self, dataflow_ids: list[str]) -> dict[str, pd.DataFrame]:
        """Descarga varios datasets y los retorna como diccionario."""
        result = {}
        for did in dataflow_ids:
            print(f"  → Descargando {did}...", end=" ", flush=True)
            try:
                result[did] = self.get(did)
                print(f"✓ ({len(result[did])} filas)")
            except Exception as e:
                print(f"✗ Error: {e}")
        return result

    def _clean(self, df: pd.DataFrame) -> pd.DataFrame:
        cols_drop = [c for c in ["DATAFLOW", "OBS_STATUS", "NOTAS_INDICADOR",
                                  "NOTAS", "FUENTE", "MULT", "DECIMALS"] if c in df.columns]
        df = df.drop(columns=cols_drop)
        df = df[df["OBS_VALUE"].notna() & (df["OBS_VALUE"] != "")]
        df["OBS_VALUE"] = pd.to_numeric(df["OBS_VALUE"], errors="coerce")
        df = df[df["OBS_VALUE"].notna()]

        if "SEXO" in df.columns:
            df["SEXO_LABEL"] = df["SEXO"].map(LABELS_SEXO).fillna(df["SEXO"])
        if "EDU" in df.columns:
            df["EDU_LABEL"] = df["EDU"].map(LABELS_EDU).fillna(df["EDU"])
        if "AREA_REF" in df.columns:
            df["REGION"] = df["AREA_REF"].astype(str).map(LABELS_REGION).fillna(df["AREA_REF"])

        if "TIME_PERIOD" in df.columns:
            tp = df["TIME_PERIOD"].astype(str)
            if tp.str.match(r"^\d{4}-M\d{2}$").any():
                df["FECHA"] = pd.to_datetime(tp.str.replace("-M", "-"), format="%Y-%m")
                df["AÑO"] = df["FECHA"].dt.year
                df["MES"] = df["FECHA"].dt.month
            elif tp.str.match(r"^\d{4}-\d{2}-\d{2}/P\d+[MDY]$").any():
                # Periodo trimestral estilo ISO 8601: "2013-01-01/P3M" -> fecha de inicio del trimestre
                df["FECHA"] = pd.to_datetime(tp.str.split("/").str[0])
                df["AÑO"] = df["FECHA"].dt.year
                df["MES"] = df["FECHA"].dt.month
                df["TRIMESTRE"] = df["FECHA"].dt.quarter
            else:
                df["AÑO"] = pd.to_numeric(df["TIME_PERIOD"], errors="coerce")

        return df.reset_index(drop=True)
