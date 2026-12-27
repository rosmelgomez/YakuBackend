"""Telemetria cruda por minuto: solo lecturas enviadas por el equipo, con los huecos visibles.

No promedia, no suaviza (ignora `ema`) y no rellena minutos sin dato.

Las cargas generadas por script guardan la fecha en segundos exactos; una lectura recibida por el
backend lleva la hora del servidor con microsegundos. Solo se entregan estas ultimas y se informa
cuantas filas quedaron fuera. Tambien se leen las tablas respaldo_*_20261021, donde quedaron las
lecturas del equipo que una carga de datos generados borro de las tablas principales.
"""

from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import bindparam, inspect, text

from src.main.core.access import require_crop_access
from src.main.core.timeUtils import utc_now_naive
from src.main.repositories import dashboardRep

ZONA = "America/Lima"
MAX_DIAS = 31
SUFIJO_RESPALDO = "_20261021"
# clave de salida -> (tabla, columna propia del sensor)
VARIABLES = {
    "humedad_suelo": ("humedad_suelo", "porcentaje"),
    "humedad_ambiente": ("humedad_ambiente", "porcentaje"),
    "temperatura_ambiente": ("temperatura_ambiente", "temperatura"),
    "temperatura_suelo": ("temperatura_suelo", "temperatura"),
}


def es_lectura_del_equipo(fecha: datetime) -> bool:
    return fecha.microsecond != 0


def _leer(db, tabla, columna, asig_ids, desde, hasta):
    consulta = text(
        f"SELECT id_asignacion, fecha, COALESCE({columna}, valor) AS valor, valido FROM {tabla} "
        "WHERE id_asignacion IN :ids AND fecha >= :desde AND fecha < :hasta"
    ).bindparams(bindparam("ids", expanding=True))
    return db.execute(consulta, {"ids": asig_ids, "desde": desde, "hasta": hasta}).all()


def armar_filas(lecturas, desde, hasta, zona):
    """Una fila por minuto entre `desde` y `hasta` (UTC naive), tenga o no lecturas.

    `lecturas` es {variable: [(fecha_utc, valor, valido), ...]}. Si un minuto tiene varias
    lecturas de una variable se agregan filas para no descartar ninguna.
    """
    por_minuto = {}
    for variable, filas in lecturas.items():
        for fecha, valor, valido in sorted(filas, key=lambda f: f[0]):
            minuto = fecha.replace(second=0, microsecond=0)
            por_minuto.setdefault(minuto, {}).setdefault(variable, []).append((fecha, valor, valido))

    salida = []
    minuto = desde
    while minuto < hasta:
        del_minuto = por_minuto.get(minuto, {})
        for i in range(max((len(v) for v in del_minuto.values()), default=1)):
            fila = {"minuto": minuto.replace(tzinfo=timezone.utc).astimezone(zona).strftime("%Y-%m-%d %H:%M")}
            for variable in VARIABLES:
                datos = del_minuto.get(variable, [])
                if i < len(datos):
                    fecha, valor, valido = datos[i]
                    fila[variable] = {
                        "utc": fecha.isoformat() + "Z",
                        "valor": float(valor) if valor is not None else None,
                        "valido": valido is not False,
                    }
                else:
                    fila[variable] = None
            salida.append(fila)
        minuto += timedelta(minutes=1)
    return salida


def obtener_telemetria_minutoServ(idCultivo: int, fecha_inicio: date, fecha_fin: date, db=None, current_user=None):
    require_crop_access(db, current_user, idCultivo)
    if fecha_fin < fecha_inicio:
        raise HTTPException(status_code=400, detail="La fecha final es anterior a la inicial")
    if (fecha_fin - fecha_inicio).days >= MAX_DIAS:
        raise HTTPException(status_code=400, detail=f"El rango maximo es de {MAX_DIAS} dias")

    zona = ZoneInfo(ZONA)

    def a_utc(dia: date) -> datetime:
        return datetime.combine(dia, time.min, zona).astimezone(timezone.utc).replace(tzinfo=None)

    desde = a_utc(fecha_inicio)
    # No se muestran como huecos los minutos que todavia no ocurren.
    ahora = utc_now_naive().replace(second=0, microsecond=0) + timedelta(minutes=1)
    hasta = min(a_utc(fecha_fin + timedelta(days=1)), ahora)

    asig_ids = [a.id for a in dashboardRep.queryObtenerDatosHistoricoAsigs(db, current_user.id_usuario, idCultivo)]
    tablas = set(inspect(db.get_bind()).get_table_names())
    lecturas, excluidas = {}, 0
    for variable, (tabla, columna) in VARIABLES.items():
        unicas = {}
        for origen in (tabla, f"respaldo_{tabla}{SUFIJO_RESPALDO}"):
            if not asig_ids or origen not in tablas:
                continue
            for id_asig, fecha, valor, valido in _leer(db, origen, columna, asig_ids, desde, hasta):
                if isinstance(fecha, str):  # SQLite
                    fecha = datetime.fromisoformat(fecha)
                if es_lectura_del_equipo(fecha):
                    unicas.setdefault((id_asig, fecha), (fecha, valor, valido))
                elif origen == tabla:
                    excluidas += 1
        lecturas[variable] = list(unicas.values())

    return {
        "zona": ZONA,
        "total": {v: len(f) for v, f in lecturas.items()},
        "excluidas": excluidas,
        "filas": armar_filas(lecturas, desde, hasta, zona),
    }
