from datetime import date


def normalize_observations(variable_id: int, payload: dict) -> list[dict]:
    raw_items = payload.get("results") or payload.get("data") or []
    cleaned: dict[date, dict] = {}

    for item in raw_items:
        raw_date = item.get("fecha") or item.get("date")
        raw_val = (
            item.get("valor") if item.get("valor") is not None else item.get("value")
        )
        if raw_date is None or raw_val is None:
            continue
        obs_date = date.fromisoformat(str(raw_date)[:10])
        cleaned[obs_date] = {
            "variable_id": variable_id,
            "obs_date": obs_date,
            "value": float(raw_val),
        }
    return list(cleaned.values())
