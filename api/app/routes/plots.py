from fastapi import APIRouter, HTTPException, Query
from app.models import Plot, PlotSummary, SpecimenSummary, Paginated
from app.database import fetch, fetchrow

router = APIRouter(prefix="/plots", tags=["Plots"])


@router.get("", response_model=Paginated)
async def list_plots(
    site_id: int | None = None,
    project_id: int | None = None,
    search: str | None = Query(None, description="Search plot_code"),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if site_id is not None:
        filters.append(f"p.site_id = ${idx}")
        params.append(site_id)
        idx += 1

    if project_id is not None:
        filters.append(
            f"p.site_id IN (SELECT sp.site_id FROM core.site_project sp WHERE sp.project_id = ${idx})"
        )
        params.append(project_id)
        idx += 1

    if search:
        filters.append(f"p.plot_code ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    total = await fetchrow(f"SELECT COUNT(*) FROM core.plot p{where}", *params)
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT p.plot_id, p.plot_code, p.altitude, p.time_stamp, p.site_id,
                   ST_X(p.position::geometry) AS longitude,
                   ST_Y(p.position::geometry) AS latitude
            FROM core.plot p{where}
            ORDER BY p.plot_id
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    items = [PlotSummary(
        plot_id=r["plot_id"],
        plot_code=r["plot_code"],
        altitude=float(r["altitude"]) if r["altitude"] else None,
        time_stamp=r["time_stamp"],
        latitude=float(r["latitude"]) if r["latitude"] else None,
        longitude=float(r["longitude"]) if r["longitude"] else None,
    ) for r in rows]

    return Paginated(
        items=items, total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/{plot_id}", response_model=Plot)
async def get_plot(plot_id: int):
    row = await fetchrow(
        """SELECT p.plot_id, p.plot_code, p.site_id, p.altitude, p.time_stamp,
                  p.map_sheet_code, p.positional_accuracy,
                  ST_X(p.position::geometry) AS longitude,
                  ST_Y(p.position::geometry) AS latitude
           FROM core.plot p WHERE p.plot_id = $1""",
        plot_id,
    )
    if not row:
        raise HTTPException(404, "Plot not found")

    specimens = await fetch(
        """SELECT s.specimen_id, s.code, s.upper_depth, s.lower_depth
           FROM core.specimen s WHERE s.plot_id = $1 ORDER BY s.upper_depth""",
        plot_id,
    )
    profiles = await fetch(
        "SELECT profile_id, profile_code FROM core.profile WHERE plot_id = $1 ORDER BY profile_id",
        plot_id,
    )
    return Plot(
        plot_id=row["plot_id"],
        plot_code=row["plot_code"],
        site_id=row["site_id"],
        altitude=float(row["altitude"]) if row["altitude"] else None,
        time_stamp=row["time_stamp"],
        map_sheet_code=row["map_sheet_code"],
        positional_accuracy=float(row["positional_accuracy"]) if row["positional_accuracy"] else None,
        latitude=float(row["latitude"]) if row["latitude"] else None,
        longitude=float(row["longitude"]) if row["longitude"] else None,
        specimens=[SpecimenSummary(
            specimen_id=s["specimen_id"],
            code=s["code"],
            upper_depth=s["upper_depth"],
            lower_depth=s["lower_depth"],
        ) for s in specimens],
        profiles=[{"profile_id": p["profile_id"], "profile_code": p["profile_code"]} for p in profiles],
    )
