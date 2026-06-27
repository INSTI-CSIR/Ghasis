from fastapi import APIRouter, HTTPException, Query
from app.models import Site, SiteSummary, PlotSummary, Paginated
from app.database import fetch, fetchrow

router = APIRouter(prefix="/sites", tags=["Sites"])


@router.get("", response_model=Paginated)
async def list_sites(
    project_id: int | None = None,
    bbox: str | None = Query(None, description="Comma-separated: min_lon,min_lat,max_lon,max_lat"),
    search: str | None = Query(None, description="Search site_code"),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if project_id is not None:
        filters.append(f"s.site_id IN (SELECT site_id FROM core.site_project WHERE project_id = ${idx})")
        params.append(project_id)
        idx += 1

    if bbox:
        parts = [float(x.strip()) for x in bbox.split(",")]
        if len(parts) == 4:
            filters.append(
                f"ST_Intersects(s.position, ST_MakeEnvelope(${idx}, ${idx+1}, ${idx+2}, ${idx+3}, 4326))"
            )
            params.extend(parts)
            idx += 4

    if search:
        filters.append(f"s.site_code ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    count_q = f"SELECT COUNT(*) FROM core.site s{where}"
    total = await fetchrow(count_q, *params)
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    data_q = f"""
        SELECT s.site_id, s.site_code, s.typical_profile,
               ST_X(s.position::geometry) AS longitude,
               ST_Y(s.position::geometry) AS latitude
        FROM core.site s{where}
        ORDER BY s.site_id
        LIMIT ${idx} OFFSET ${idx+1}
    """
    params.extend([page_size, offset])
    rows = await fetch(data_q, *params)

    items = [SiteSummary(
        site_id=r["site_id"],
        site_code=r["site_code"],
        latitude=float(r["latitude"]) if r["latitude"] else None,
        longitude=float(r["longitude"]) if r["longitude"] else None,
    ) for r in rows]

    return Paginated(
        items=items,
        total=total_count,
        page=page,
        page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/{site_id}", response_model=Site)
async def get_site(site_id: int):
    row = await fetchrow(
        """SELECT s.site_id, s.site_code, s.typical_profile,
                  ST_X(s.position::geometry) AS longitude,
                  ST_Y(s.position::geometry) AS latitude
           FROM core.site s WHERE s.site_id = $1""",
        site_id,
    )
    if not row:
        raise HTTPException(404, "Site not found")

    plots = await fetch(
        """SELECT p.plot_id, p.plot_code, p.altitude, p.time_stamp,
                  ST_X(p.position::geometry) AS longitude,
                  ST_Y(p.position::geometry) AS latitude
           FROM core.plot p WHERE p.site_id = $1 ORDER BY p.plot_id""",
        site_id,
    )
    return Site(
        site_id=row["site_id"],
        site_code=row["site_code"],
        typical_profile=row["typical_profile"],
        latitude=float(row["latitude"]) if row["latitude"] else None,
        longitude=float(row["longitude"]) if row["longitude"] else None,
        plots=[PlotSummary(
            plot_id=p["plot_id"],
            plot_code=p["plot_code"],
            altitude=float(p["altitude"]) if p["altitude"] else None,
            time_stamp=p["time_stamp"],
            latitude=float(p["latitude"]) if p["latitude"] else None,
            longitude=float(p["longitude"]) if p["longitude"] else None,
        ) for p in plots],
    )


