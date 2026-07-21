from fastapi import APIRouter, Query
from app.models import Organisation, Individual, Paginated
from app.database import fetch, fetchrow

router = APIRouter(prefix="/organisations", tags=["Organisations"])


@router.get("", response_model=Paginated)
async def list_organisations(
    search: str | None = Query(None, description="Search by name"),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if search:
        filters.append(f"name ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    total = await fetchrow(
        f"SELECT COUNT(*) FROM metadata.organisation{where}", *params
    )
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT organisation_id, name, email, telephone, url
            FROM metadata.organisation{where}
            ORDER BY name
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    return Paginated(
        items=[Organisation(**r) for r in rows],
        total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/individuals", response_model=Paginated)
async def list_individuals(
    search: str | None = Query(None, description="Search by name"),
    organisation_id: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if search:
        filters.append(f"i.name ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    if organisation_id is not None:
        filters.append(
            f"i.individual_id IN "
            f"(SELECT oi.individual_id FROM metadata.organisation_individual oi WHERE oi.organisation_id = ${idx})"
        )
        params.append(organisation_id)
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    total = await fetchrow(f"SELECT COUNT(*) FROM metadata.individual i{where}", *params)
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT i.individual_id, i.name, i.honorific_title, i.email, i.telephone, i.url
            FROM metadata.individual i{where}
            ORDER BY i.name
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    return Paginated(
        items=[Individual(**r) for r in rows],
        total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )
