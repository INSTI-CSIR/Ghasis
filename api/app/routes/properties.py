from fastapi import APIRouter, Query
from app.models import PhysChemProperty, PhysChemProcedure, UnitOfMeasure, Paginated
from app.database import fetch, fetchrow

router = APIRouter(prefix="/properties", tags=["Properties"])


@router.get("/phys-chem", response_model=Paginated)
async def list_phys_chem_properties(
    search: str | None = Query(None, description="Search by label"),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if search:
        filters.append(f"label ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    total = await fetchrow(
        f"SELECT COUNT(*) FROM core.property_phys_chem{where}", *params
    )
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT property_phys_chem_id, label, uri
            FROM core.property_phys_chem{where}
            ORDER BY label
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    return Paginated(
        items=[PhysChemProperty(**r) for r in rows],
        total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/procedures", response_model=Paginated)
async def list_procedures(
    search: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if search:
        filters.append(f"label ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    total = await fetchrow(
        f"SELECT COUNT(*) FROM core.procedure_phys_chem{where}", *params
    )
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT procedure_phys_chem_id, label, uri, broader_id
            FROM core.procedure_phys_chem{where}
            ORDER BY label
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    return Paginated(
        items=[PhysChemProcedure(**r) for r in rows],
        total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/units", response_model=Paginated)
async def list_units(
    search: str | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if search:
        filters.append(f"label ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    total = await fetchrow(
        f"SELECT COUNT(*) FROM core.unit_of_measure{where}", *params
    )
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT unit_of_measure_id, label, uri
            FROM core.unit_of_measure{where}
            ORDER BY label
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    return Paginated(
        items=[UnitOfMeasure(**r) for r in rows],
        total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )
