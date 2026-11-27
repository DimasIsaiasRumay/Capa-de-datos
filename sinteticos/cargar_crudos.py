"""Carga el CSV de datos sintéticos en crudos.planilla_produccion_sintetica.

Usa el rol capa_datos leyendo las credenciales desde variables de entorno (.env).
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import psycopg
from dotenv import load_dotenv

COLUMNAS_CSV = [
    "id_registro",
    "fecha",
    "dia",
    "mes",
    "año",
    "hora_inicio",
    "hora_fin",
    "proyecto",
    "trabajo_realizado",
    "operario",
    "sector",
    "cantidad_total",
    "cantidad_producida",
    "cantidad_no_conforme",
    "minutos_demora",
    "razon_demora",
    "tipo_dia",
    "horas_trabajadas",
    "horas_trabajadas_decimal",
    "hora_extra",
    "tiempo_hora_extra",
    "tiempo_hora_extra_decimal",
]

DDL = """
CREATE TABLE IF NOT EXISTS crudos.planilla_produccion_sintetica (
    id_registro TEXT,
    fecha TEXT,
    dia TEXT,
    mes TEXT,
    anio_origen TEXT,
    hora_inicio TEXT,
    hora_fin TEXT,
    proyecto TEXT,
    trabajo_realizado TEXT,
    operario TEXT,
    sector TEXT,
    cantidad_total TEXT,
    cantidad_producida TEXT,
    cantidad_no_conforme TEXT,
    minutos_demora TEXT,
    razon_demora TEXT,
    tipo_dia TEXT,
    horas_trabajadas TEXT,
    horas_trabajadas_decimal TEXT,
    hora_extra TEXT,
    tiempo_hora_extra TEXT,
    tiempo_hora_extra_decimal TEXT,
    lote_id TEXT NOT NULL,
    extraido_en TIMESTAMPTZ NOT NULL,
    fuente TEXT NOT NULL,
    huella TEXT NOT NULL
);
"""


def _huella(fila: dict[str, str]) -> str:
    payload = json.dumps([fila[c] for c in COLUMNAS_CSV], ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main() -> None:
    load_dotenv()
    csv_path = Path("datos/sinteticos/base_de_datos.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"No existe {csv_path}. Corré primero sinteticos/generar.py")

    ahora = datetime.now(timezone.utc)
    lote_id = f"sintetico-{ahora.strftime('%Y%m%dT%H%M%SZ')}"

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNAS_CSV:
            raise ValueError(f"Encabezados inesperados: {reader.fieldnames}")
        registros = [
            (
                *(fila[c] for c in COLUMNAS_CSV),
                lote_id,
                ahora,
                "sintetico",
                _huella(fila),
            )
            for fila in reader
        ]

    with psycopg.connect(
        host=os.environ["SUPABASE_HOST"],
        port=int(os.environ.get("SUPABASE_PORT", "5432")),
        user=os.environ["SUPABASE_USER"],
        password=os.environ["SUPABASE_PASSWORD"],
        dbname=os.environ.get("SUPABASE_DBNAME", "postgres"),
        sslmode="require",
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
            cur.execute("TRUNCATE TABLE crudos.planilla_produccion_sintetica;")
            cur.executemany(
                """
                INSERT INTO crudos.planilla_produccion_sintetica (
                    id_registro, fecha, dia, mes, anio_origen,
                    hora_inicio, hora_fin, proyecto, trabajo_realizado,
                    operario, sector, cantidad_total, cantidad_producida,
                    cantidad_no_conforme, minutos_demora, razon_demora,
                    tipo_dia, horas_trabajadas, horas_trabajadas_decimal,
                    hora_extra, tiempo_hora_extra, tiempo_hora_extra_decimal,
                    lote_id, extraido_en, fuente, huella
                ) VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s, %s
                )
                """,
                registros,
            )
        conn.commit()

    print(f"Cargadas {len(registros)} filas en crudos.planilla_produccion_sintetica (lote={lote_id})")


if __name__ == "__main__":
    main()
