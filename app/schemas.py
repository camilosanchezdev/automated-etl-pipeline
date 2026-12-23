from datetime import date, datetime

from pydantic import BaseModel


class ObservationOut(BaseModel):
    variable_id: int
    obs_date: date
    value: float

    model_config = {"from_attributes": True}


class EtlRunOut(BaseModel):
    id: int
    status: str
    rows_upserted: int
    started_at: datetime
    finished_at: datetime | None
    error_message: str | None

    model_config = {"from_attributes": True}
