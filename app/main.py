from datetime import date, datetime, timedelta, timezone
from functools import partial

from fastapi import BackgroundTasks, Depends, FastAPI, Query
from fastapi.concurrency import asynccontextmanager
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.db import Base, SessionLocal, engine, get_db
from app.etl.extract import fetch_variable_series
from app.etl.load import upsert_observations
from app.etl.transform import normalize_observations
from app.models import EtlRun, MonetaryObservation
from app.scheduler import start_scheduler, stop_scheduler
from app.schemas import EtlRunOut, ObservationOut


async def run_etl_pipeline(days_back: int = 7) -> None:
    db = SessionLocal()
    run = EtlRun(status="running")
    db.add(run)
    db.commit()
    db.refresh(run)

    date_to = date.today()
    date_from = date_to - timedelta(days=days_back)
    total_rows = 0

    try:
        for var_id in settings.variable_ids:
            payload = await fetch_variable_series(
                var_id, date_from=date_from, date_to=date_to
            )
            rows = normalize_observations(var_id, payload)
            total_rows += upsert_observations(db, rows)
        run.status = "success"
        run.rows_upserted = total_rows
    except Exception as exc:
        db.rollback()
        run.status = "failed"
        run.error_message = str(exc)[:1000]
    finally:
        run.finished_at = datetime.now(timezone.utc)
        db.commit()
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    scheduler = start_scheduler(partial(run_etl_pipeline, days_back=7))
    try:
        yield
    finally:
        stop_scheduler(scheduler)


app = FastAPI(title="BCRA ETL API", lifespan=lifespan)


@app.post("/etl/run", response_model=dict)
async def trigger_etl(
    background_tasks: BackgroundTasks, days_back: int = Query(7, ge=1, le=365)
):
    background_tasks.add_task(run_etl_pipeline, days_back)
    return {"status": "queued", "days_back": days_back}


@app.get("/etl/runs", response_model=list[EtlRunOut])
def list_runs(db: Session = Depends(get_db)):
    stmt = select(EtlRun).order_by(EtlRun.id.desc()).limit(20)
    return list(db.scalars(stmt))


@app.get("/observations/{variable_id}", response_model=list[ObservationOut])
def get_observations(
    variable_id: int,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    stmt = select(MonetaryObservation).where(
        MonetaryObservation.variable_id == variable_id
    )
    if date_from:
        stmt = stmt.where(MonetaryObservation.obs_date >= date_from)
    if date_to:
        stmt = stmt.where(MonetaryObservation.obs_date <= date_to)
    stmt = stmt.order_by(MonetaryObservation.obs_date.desc())
    return list(db.scalars(stmt))
