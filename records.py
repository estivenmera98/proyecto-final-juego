import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path


CARPETA_DATOS = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share")
RUTA_RECORDS = CARPETA_DATOS / "JuegoDelAhorcado" / "records.sqlite3"


@contextmanager
def abrir_records(ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(ruta, timeout=1)) as conexion, conexion:
        conexion.execute(
            "CREATE TABLE IF NOT EXISTS records (nivel TEXT PRIMARY KEY, racha INTEGER)"
        )
        yield conexion


def cargar_records(ruta):
    with abrir_records(ruta) as conexion:
        return dict(conexion.execute("SELECT nivel, racha FROM records"))


def guardar_record(ruta, nivel, racha):
    with abrir_records(ruta) as conexion:
        conexion.execute(
            """
            INSERT INTO records (nivel, racha) VALUES (?, ?)
            ON CONFLICT (nivel) DO UPDATE SET racha = MAX(records.racha, excluded.racha)
            """,
            (nivel, racha),
        )
        return conexion.execute(
            "SELECT racha FROM records WHERE nivel = ?", (nivel,)
        ).fetchone()[0]
