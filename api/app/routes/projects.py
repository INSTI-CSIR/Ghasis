from fastapi import APIRouter, HTTPException, Query
from app.models import Project, ProjectDetail, SiteSummary, Paginated
from app.database import fetch, fetchrow

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=Paginated)
async def list_projects(
    search: str | None = Query(None, description="Search project name"),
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

    total = await fetchrow(f"SELECT COUNT(*) FROM core.project{where}", *params)
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"SELECT project_id, name FROM core.project{where} ORDER BY name LIMIT ${idx} OFFSET ${idx+1}",
        *params,
    )

    return Paginated(
        items=[Project(project_id=r["project_id"], name=r["name"]) for r in rows],
        total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/{project_id}", response_model=ProjectDetail)
async def get_project(project_id: int):
    row = await fetchrow(
        "SELECT project_id, name FROM core.project WHERE project_id = $1",
        project_id,
    )
    if not row:
        raise HTTPException(404, "Project not found")

    sites = await fetch(
        """SELECT s.site_id, s.site_code,
                  ST_X(s.position::geometry) AS longitude,
                  ST_Y(s.position::geometry) AS latitude
           FROM core.site s
           JOIN core.site_project sp ON s.site_id = sp.site_id
           WHERE sp.project_id = $1
           ORDER BY s.site_id""",
        project_id,
    )

    return ProjectDetail(
        project_id=row["project_id"],
        name=row["name"],
        sites=[SiteSummary(
            site_id=s["site_id"],
            site_code=s["site_code"],
            latitude=float(s["latitude"]) if s["latitude"] else None,
            longitude=float(s["longitude"]) if s["longitude"] else None,
        ) for s in sites],
    )
