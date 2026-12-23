from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import MonetaryObservation


def upsert_observations(db: Session, rows: list[dict]) -> int:
    if not rows:
        return 0

    stmt = insert(MonetaryObservation).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=["variable_id", "obs_date"], set_={"value": stmt.excluded.value}
    )
    result = db.execute(stmt)
    db.commit()
    return result.rowcount or len(rows)
