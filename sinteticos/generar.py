"""Generador reproducible de datos sintéticos con la forma exacta de 'Base de datos'.

No usa ningún dato real de la empresa ni nombres de personas (F9).
Siembra a propósito los casos malos de la pregunta 47 aplicables a esta hoja
para ejercitar los tests de calidad.
"""

from __future__ import annotations

import argparse
import csv
import random
from datetime import date, time, timedelta
from pathlib import Path

ENCABEZADOS = [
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

DIAS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES_ES = [
    "",
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]

OPERARIOS = [f"OPR-{i:02d}" for i in range(1, 13)]
PROYECTOS = [f"OT-26-{i:02d}-1" for i in range(15, 30)]
SECTORES = [
    "Soldadura",
    "Corte Láser",
    "Plegado",
    "Mecanizado",
    "Pintura",
    "Armado",
    "Logística",
    "Corte Manual",
    "Punzonado",
    "Rolado",
    "Corte Plasma",
    "IND-Limpieza",
    "IND-Mantenimiento",
]
TRABAJOS = [
    "Armado de estructura",
    "Soldadura de chasis",
    "Corte de chapas",
    "Plegado de paneles",
    "Mecanizado de ejes",
    "Pintura base y terminación",
    "Movimiento interno",
    "Limpieza de puesto",
]
RAZONES_DEMORA = ["", "", "", "", "Falta de material", "Ajuste de máquina", "Espera de plano"]


def _formato_hhmm(minutos_totales: int) -> str:
    signo = "-" if minutos_totales < 0 else ""
    abs_min = abs(minutos_totales)
    horas, mins = divmod(abs_min, 60)
    return f"{signo}{horas:02d}:{mins:02d}"


def _construir_fila(
    *,
    id_registro: str,
    fecha: date,
    hora_inicio: time,
    hora_fin: time,
    proyecto: str,
    trabajo: str,
    operario: str,
    sector: str,
    cantidad_total: str,
    cantidad_producida: str,
    cantidad_no_conforme: str,
    minutos_demora: int,
    razon_demora: str,
    mes_override: str | None = None,
) -> dict[str, str]:
    es_habil = fecha.weekday() < 5
    tipo_dia = "Habil" if es_habil else "No habil"

    min_ini = hora_inicio.hour * 60 + hora_inicio.minute
    min_fin = hora_fin.hour * 60 + hora_fin.minute
    duracion_min = min_fin - min_ini
    horas_dec = round(duracion_min / 60, 2)

    # Regla v1: extra = lo que pasa de 14:30 en día hábil, o todo en día no hábil
    limite_extra = 14 * 60 + 30
    if duracion_min <= 0:
        extra_min = 0
    elif not es_habil:
        extra_min = duracion_min
    else:
        extra_min = max(0, min_fin - max(min_ini, limite_extra))

    extra_dec = round(extra_min / 60, 2)

    return {
        "id_registro": id_registro,
        "fecha": fecha.strftime("%d/%m/%Y"),
        "dia": DIAS_ES[fecha.weekday()],
        "mes": mes_override if mes_override is not None else MESES_ES[fecha.month],
        "año": str(fecha.year),
        "hora_inicio": hora_inicio.strftime("%H:%M"),
        "hora_fin": hora_fin.strftime("%H:%M"),
        "proyecto": proyecto,
        "trabajo_realizado": trabajo,
        "operario": operario,
        "sector": sector,
        "cantidad_total": cantidad_total,
        "cantidad_producida": cantidad_producida,
        "cantidad_no_conforme": cantidad_no_conforme,
        "minutos_demora": str(minutos_demora) if minutos_demora > 0 else "",
        "razon_demora": razon_demora if minutos_demora > 0 else "",
        "tipo_dia": tipo_dia,
        "horas_trabajadas": _formato_hhmm(duracion_min),
        "horas_trabajadas_decimal": f"{horas_dec:.2f}",
        "hora_extra": "Sí" if extra_min > 0 else "No",
        "tiempo_hora_extra": _formato_hhmm(extra_min) if extra_min > 0 else "00:00",
        "tiempo_hora_extra_decimal": f"{extra_dec:.2f}",
    }


def generar_filas(seed: int = 42, cantidad_limpias: int = 200) -> list[dict[str, str]]:
    rng = random.Random(seed)
    inicio = date(2026, 10, 1)
    dias_octubre = [inicio + timedelta(days=d) for d in range(31) if (inicio + timedelta(days=d)).weekday() < 6]

    tramos_posibles = [
        (time(6, 0), time(10, 0)),
        (time(10, 0), time(14, 30)),
        (time(6, 0), time(14, 30)),
        (time(14, 30), time(16, 30)),
        (time(7, 30), time(12, 0)),
        (time(12, 30), time(15, 30)),
    ]

    filas: list[dict[str, str]] = []
    usados: set[tuple[str, str, str, str, str, str]] = set()
    seq = 1

    while len(filas) < cantidad_limpias:
        fecha = rng.choice(dias_octubre)
        h_ini, h_fin = rng.choice(tramos_posibles)
        operario = rng.choice(OPERARIOS)
        sector = rng.choice(SECTORES)
        proyecto = "" if sector.startswith("IND-") else rng.choice(PROYECTOS)
        clave = (fecha.isoformat(), h_ini.isoformat(), h_fin.isoformat(), operario, proyecto, sector)
        if clave in usados:
            continue
        usados.add(clave)

        # Solo ~36 % trae cantidad producida (igual que la planilla real)
        tiene_cant = (not sector.startswith("IND-")) and rng.random() < 0.36
        cant_tot = str(rng.randint(2, 20)) if tiene_cant else ""
        cant_prod = str(rng.randint(1, int(cant_tot))) if tiene_cant else ""
        cant_nc = str(rng.choice([0, 0, 0, 1])) if tiene_cant else ""

        razon = rng.choice(RAZONES_DEMORA)
        min_demora = rng.choice([15, 30, 45]) if razon else 0

        filas.append(
            _construir_fila(
                id_registro=f"SYN-{seq:05d}",
                fecha=fecha,
                hora_inicio=h_ini,
                hora_fin=h_fin,
                proyecto=proyecto,
                trabajo=rng.choice(TRABAJOS),
                operario=operario,
                sector=sector,
                cantidad_total=cant_tot,
                cantidad_producida=cant_prod,
                cantidad_no_conforme=cant_nc,
                minutos_demora=min_demora,
                razon_demora=razon,
            )
        )
        seq += 1

    # --- Casos malos sembrados a propósito (Pregunta 47) ---

    # Caso 1: mes guardado distinto del mes de la fecha
    filas.append(
        _construir_fila(
            id_registro=f"SYN-{seq:05d}",
            fecha=date(2026, 7, 1),
            hora_inicio=time(6, 0),
            hora_fin=time(10, 0),
            proyecto="OT-26-15-1",
            trabajo="Soldadura de chasis",
            operario="OPR-01",
            sector="Soldadura",
            cantidad_total="",
            cantidad_producida="",
            cantidad_no_conforme="",
            minutos_demora=0,
            razon_demora="",
            mes_override="junio",
        )
    )
    seq += 1

    # Caso 2: sector sin equivalente en las 11 celdas ni en IND-
    filas.append(
        _construir_fila(
            id_registro=f"SYN-{seq:05d}",
            fecha=date(2026, 10, 5),
            hora_inicio=time(6, 0),
            hora_fin=time(9, 0),
            proyecto="OT-26-16-1",
            trabajo="Tarea en sector viejo",
            operario="OPR-02",
            sector="Sector Sin Mapear",
            cantidad_total="",
            cantidad_producida="",
            cantidad_no_conforme="",
            minutos_demora=0,
            razon_demora="",
        )
    )
    seq += 1

    # Caso 3: registro productivo sin proyecto
    filas.append(
        _construir_fila(
            id_registro=f"SYN-{seq:05d}",
            fecha=date(2026, 10, 6),
            hora_inicio=time(6, 0),
            hora_fin=time(8, 30),
            proyecto="",
            trabajo="Armado de estructura",
            operario="OPR-03",
            sector="Armado",
            cantidad_total="",
            cantidad_producida="",
            cantidad_no_conforme="",
            minutos_demora=0,
            razon_demora="",
        )
    )
    seq += 1

    # Caso 4: copia exacta de un registro existente (distinto id_registro)
    duplicado = dict(filas[0])
    duplicado["id_registro"] = f"SYN-{seq:05d}"
    filas.append(duplicado)
    seq += 1

    # Caso 5a: tramo mayor a 12 horas (14,5 h)
    filas.append(
        _construir_fila(
            id_registro=f"SYN-{seq:05d}",
            fecha=date(2026, 10, 8),
            hora_inicio=time(6, 0),
            hora_fin=time(20, 30),
            proyecto="OT-26-17-1",
            trabajo="Soldadura de chasis",
            operario="OPR-04",
            sector="Soldadura",
            cantidad_total="",
            cantidad_producida="",
            cantidad_no_conforme="",
            minutos_demora=0,
            razon_demora="",
        )
    )
    seq += 1

    # Caso 5b: hora_fin anterior a hora_inicio
    filas.append(
        _construir_fila(
            id_registro=f"SYN-{seq:05d}",
            fecha=date(2026, 10, 9),
            hora_inicio=time(14, 0),
            hora_fin=time(10, 0),
            proyecto="OT-26-18-1",
            trabajo="Plegado de paneles",
            operario="OPR-05",
            sector="Plegado",
            cantidad_total="",
            cantidad_producida="",
            cantidad_no_conforme="",
            minutos_demora=0,
            razon_demora="",
        )
    )
    seq += 1

    # Caso 11: id_registro repetido
    filas.append(
        _construir_fila(
            id_registro=filas[0]["id_registro"],
            fecha=date(2026, 10, 12),
            hora_inicio=time(6, 0),
            hora_fin=time(10, 0),
            proyecto="OT-26-19-1",
            trabajo="Corte de chapas",
            operario="OPR-06",
            sector="Corte Láser",
            cantidad_total="",
            cantidad_producida="",
            cantidad_no_conforme="",
            minutos_demora=0,
            razon_demora="",
        )
    )

    return filas


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera datos sintéticos de planilla de producción.")
    parser.add_argument("--seed", type=int, default=42, help="Semilla fija para reproducibilidad.")
    parser.add_argument(
        "--salida",
        type=Path,
        default=Path("datos/sinteticos/base_de_datos.csv"),
        help="Ruta del CSV de salida (por defecto dentro de datos/, ignorado por git).",
    )
    args = parser.parse_args()

    filas = generar_filas(seed=args.seed)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    with args.salida.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=ENCABEZADOS)
        writer.writeheader()
        writer.writerows(filas)

    print(f"Generadas {len(filas)} filas sintéticas (seed={args.seed}) en {args.salida}")


if __name__ == "__main__":
    main()
