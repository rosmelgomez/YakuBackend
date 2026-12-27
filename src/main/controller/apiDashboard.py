from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from src.main.core.bffAuth import get_current_user_or_bff
from src.main.core.dependencies import get_db
from src.main.dtos.dashboardDto import (
    CooldownUpdateModel,
    NotifConfigListModel,
    NotifConfigUpdateModel,
    RelayDurationUpdateModel,
    RiegoStopModel,
    TelemetriaBombaToggleModel,
    UmbralesUpdateModel,
)
from src.main.service import dashboardServ, telemetriaMinutoServ

router = APIRouter(tags=["Dashboard y Control"])


@router.get("/dashboard/data")
def get_dashboard_data(
    response: Response,
    fecha_inicio: Optional[date] = Query(None, description="Inicio del rango (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fin del rango (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    if fecha_inicio is not None and fecha_fin is not None:
        response.headers["Cache-Control"] = "no-store"
    else:
        response.headers["Cache-Control"] = "private, max-age=15, stale-while-revalidate=30"
    return dashboardServ.get_dashboard_dataServ(
        db=db, current_user=current_user, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin
    )


@router.get("/dashboard/cultivos-base")
def get_cultivos_base(
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    response.headers["Cache-Control"] = "private, max-age=60, stale-while-revalidate=120"
    return dashboardServ.get_cultivos_baseServ(db=db, current_user=current_user)


@router.get("/dashboard/alertas")
def get_alertas_data_endpoint(
    idCultivo: int,
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    response.headers["Cache-Control"] = "private, max-age=15, stale-while-revalidate=30"
    return dashboardServ.get_alertas_data_endpointServ(
        idCultivo=idCultivo, db=db, current_user=current_user
    )


@router.get("/dashboard/historico")
def get_historico_data_endpoint(
    idCultivo: int,
    response: Response,
    dias: int = 30,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    response.headers["Cache-Control"] = "private, max-age=60, stale-while-revalidate=120"
    return dashboardServ.get_historico_data_endpointServ(
        idCultivo=idCultivo, dias=dias, db=db, current_user=current_user
    )


@router.get("/dashboard/telemetria-minuto")
def get_telemetria_minuto(
    idCultivo: int,
    fecha_inicio: date,
    fecha_fin: date,
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    response.headers["Cache-Control"] = "no-store"
    return telemetriaMinutoServ.obtener_telemetria_minutoServ(
        idCultivo=idCultivo, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin,
        db=db, current_user=current_user,
    )


@router.get("/dashboard/ml")
def get_ml_dashboard_data_endpoint(
    idCultivo: int,
    response: Response,
    rango: Optional[str] = Query(None, description="Rango rápido: 6h, 24h, 7d o 30d"),
    fecha_inicio: Optional[date] = Query(None, description="Inicio del rango (YYYY-MM-DD)"),
    fecha_fin: Optional[date] = Query(None, description="Fin del rango (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    con_filtro = rango is not None or (fecha_inicio is not None and fecha_fin is not None)
    response.headers["Cache-Control"] = (
        "no-store" if con_filtro else "private, max-age=60, stale-while-revalidate=120"
    )
    return dashboardServ.get_ml_dashboard_data_endpointServ(
        idCultivo=idCultivo, db=db, current_user=current_user,
        rango=rango, fecha_inicio=fecha_inicio, fecha_fin=fecha_fin,
    )


@router.get("/control/data")
def get_control_data(
    idCultivo: int,
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    return dashboardServ.get_control_dataServ(
        idCultivo=idCultivo, db=db, current_user=current_user
    )


@router.get("/control/{idCultivo}")
def get_control_data_by_id(
    idCultivo: int,
    response: Response,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    data = dashboardServ.get_control_dataServ(
        idCultivo=idCultivo, db=db, current_user=current_user
    )
    if isinstance(data, dict):
        return {"success": True, "data": data, **data}
    return {"success": True, "data": data}


@router.patch("/control/configuracion/rele")
def update_max_relay_duration(
    data: RelayDurationUpdateModel,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    return dashboardServ.update_max_relay_durationServ(
        data=data, db=db, current_user=current_user
    )


@router.patch("/control/configuracion/cooldown")
def update_cooldown(
    data: CooldownUpdateModel,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    return dashboardServ.update_cooldownServ(
        data=data, db=db, current_user=current_user
    )


@router.post("/control/bomba/toggle-by-telemetria")
def toggle_bomba_by_telemetria(
    data: TelemetriaBombaToggleModel,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    return dashboardServ.toggle_bomba_by_telemetriaServ(
        data=data, db=db, current_user=current_user
    )


@router.post("/control/riego/detener")
def detener_riego(
    data: RiegoStopModel,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    return dashboardServ.detener_riego_cultivoServ(
        data=data, db=db, current_user=current_user
    )


@router.post("/control/umbrales")
def update_umbrales(
    data: UmbralesUpdateModel,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    return dashboardServ.update_umbralesServ(
        data=data, db=db, current_user=current_user
    )


@router.get("/dashboard/alertas/config", response_model=NotifConfigListModel)
def get_notif_config(
    db: Session = Depends(get_db), current_user=Depends(get_current_user_or_bff)
):
    return dashboardServ.get_notif_configServ(db=db, current_user=current_user)


@router.post("/dashboard/alertas/config")
def update_notif_config(
    data: NotifConfigUpdateModel,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_or_bff),
):
    return dashboardServ.update_notif_configServ(
        data=data, db=db, current_user=current_user
    )
