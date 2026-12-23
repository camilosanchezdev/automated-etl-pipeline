from datetime import date

import httpx

from app.config import settings


async def fetch_variable_series(
    variable_id: int, date_from: date | None = None, date_to: date | None = None
) -> dict:
    params: dict[str, str | int] = {"limit": 1000, "offset": 0}
    if date_from:
        params["desde"] = date_from.isoformat()
    if date_to:
        params["hasta"] = date_to.isoformat()

    url = f"{settings.bcra_base_url}/monetarias/{variable_id}"

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        return resp.json()
