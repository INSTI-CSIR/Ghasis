import csv
import io
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from app.database import fetch

router = APIRouter(prefix="/exports", tags=["Exports"])


@router.get("/sites")
async def export_sites_csv(
    project_id: int | None = None,
    bbox: str | None = None,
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

    where = " WHERE " + " AND ".join(filters) if filters else ""

    rows = await fetch(
        f"""SELECT s.site_id, s.site_code,
                   ST_X(s.position::geometry) AS longitude,
                   ST_Y(s.position::geometry) AS latitude,
                   ARRAY_AGG(DISTINCT p.name) AS projects,
                   COUNT(DISTINCT pl.plot_id) AS plot_count
            FROM core.site s
            LEFT JOIN core.site_project sp ON s.site_id = sp.site_id
            LEFT JOIN core.project p ON sp.project_id = p.project_id
            LEFT JOIN core.plot pl ON s.site_id = pl.site_id
            {where}
            GROUP BY s.site_id, s.site_code, s.position
            ORDER BY s.site_id""",
        *params,
    )

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["site_id", "site_code", "longitude", "latitude", "projects", "plot_count"])
    for r in rows:
        writer.writerow([
            r["site_id"], r["site_code"], r["longitude"], r["latitude"],
            ", ".join(p for p in r["projects"] if p) if r["projects"] else "",
            r["plot_count"],
        ])

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ghasis_sites.csv"},
    )


@router.get("/results")
async def export_results_csv(
    property_id: int | None = None,
    plot_id: int | None = None,
    site_id: int | None = None,
    project_id: int | None = None,
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if property_id is not None:
        filters.append(f"o.property_phys_chem_id = ${idx}")
        params.append(property_id)
        idx += 1

    if plot_id is not None:
        filters.append(f"sp.plot_id = ${idx}")
        params.append(plot_id)
        idx += 1

    if site_id is not None:
        filters.append(f"sp.plot_id IN (SELECT plot_id FROM core.plot WHERE site_id = ${idx})")
        params.append(site_id)
        idx += 1

    if project_id is not None:
        filters.append(
            f"sp.plot_id IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id IN "
            f"(SELECT sp2.site_id FROM core.site_project sp2 WHERE sp2.project_id = ${idx}))"
        )
        params.append(project_id)
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    rows = await fetch(
        f"""SELECT r.result_phys_chem_specimen_id, r.value,
                   sp.code AS specimen_code, sp.upper_depth, sp.lower_depth,
                   pl.plot_code, pl.plot_id,
                   s.site_code, s.site_id,
                   p.label AS property_label,
                   pr.label AS procedure_label,
                   u.label AS unit_label
            FROM core.result_phys_chem_specimen r
            JOIN core.observation_phys_chem_specimen o
                ON r.observation_phys_chem_specimen_id = o.observation_phys_chem_specimen_id
            JOIN core.specimen sp ON r.specimen_id = sp.specimen_id
            JOIN core.plot pl ON sp.plot_id = pl.plot_id
            JOIN core.site s ON pl.site_id = s.site_id
            JOIN core.property_phys_chem p ON o.property_phys_chem_id = p.property_phys_chem_id
            JOIN core.procedure_phys_chem pr ON o.procedure_phys_chem_id = pr.procedure_phys_chem_id
            JOIN core.unit_of_measure u ON o.unit_of_measure_id = u.unit_of_measure_id
            {where}
            ORDER BY s.site_code, pl.plot_code, sp.upper_depth, p.label""",
        *params,
    )

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow([
        "result_id", "site_code", "site_id", "plot_code", "plot_id",
        "specimen_code", "upper_depth", "lower_depth",
        "property", "procedure", "unit", "value",
    ])
    for r in rows:
        writer.writerow([
            r["result_phys_chem_specimen_id"], r["site_code"], r["site_id"],
            r["plot_code"], r["plot_id"], r["specimen_code"],
            r["upper_depth"], r["lower_depth"],
            r["property_label"], r["procedure_label"], r["unit_label"],
            float(r["value"]),
        ])

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ghasis_results.csv"},
    )


@router.get("/specimens")
async def export_specimens_csv(
    site_id: int | None = None,
    plot_id: int | None = None,
    project_id: int | None = None,
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if plot_id is not None:
        filters.append(f"sp.plot_id = ${idx}")
        params.append(plot_id)
        idx += 1

    if site_id is not None:
        filters.append(f"sp.plot_id IN (SELECT plot_id FROM core.plot WHERE site_id = ${idx})")
        params.append(site_id)
        idx += 1

    if project_id is not None:
        filters.append(
            f"sp.plot_id IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id IN "
            f"(SELECT sp2.site_id FROM core.site_project sp2 WHERE sp2.project_id = ${idx}))"
        )
        params.append(project_id)
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    rows = await fetch(
        f"""SELECT sp.specimen_id, sp.code, sp.upper_depth, sp.lower_depth,
                   pl.plot_code, pl.plot_id,
                   s.site_code, s.site_id
            FROM core.specimen sp
            JOIN core.plot pl ON sp.plot_id = pl.plot_id
            JOIN core.site s ON pl.site_id = s.site_id
            {where}
            ORDER BY s.site_code, pl.plot_code, sp.upper_depth""",
        *params,
    )

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["specimen_id", "code", "upper_depth", "lower_depth",
                     "plot_code", "plot_id", "site_code", "site_id"])
    for r in rows:
        writer.writerow([
            r["specimen_id"], r["code"], r["upper_depth"], r["lower_depth"],
            r["plot_code"], r["plot_id"], r["site_code"], r["site_id"],
        ])

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ghasis_specimens.csv"},
    )


@router.get("/plots")
async def export_plots_csv(
    site_id: int | None = None,
    project_id: int | None = None,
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

    where = " WHERE " + " AND ".join(filters) if filters else ""

    rows = await fetch(
        f"""SELECT p.plot_id, p.plot_code, p.altitude, p.time_stamp,
                   p.map_sheet_code, p.positional_accuracy,
                   ST_X(p.position::geometry) AS longitude,
                   ST_Y(p.position::geometry) AS latitude,
                   s.site_code, s.site_id,
                   ARRAY_AGG(DISTINCT spc.code) FILTER (WHERE spc.code IS NOT NULL) AS specimen_codes,
                   COUNT(DISTINCT spc.specimen_id) AS specimen_count
            FROM core.plot p
            JOIN core.site s ON p.site_id = s.site_id
            LEFT JOIN core.specimen spc ON p.plot_id = spc.plot_id
            {where}
            GROUP BY p.plot_id, p.plot_code, p.altitude, p.time_stamp,
                     p.map_sheet_code, p.positional_accuracy, p.position, s.site_code, s.site_id
            ORDER BY s.site_code, p.plot_code""",
        *params,
    )

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["plot_id", "plot_code", "altitude", "time_stamp",
                     "map_sheet_code", "positional_accuracy",
                     "longitude", "latitude", "site_code", "site_id",
                     "specimen_count"])
    for r in rows:
        writer.writerow([
            r["plot_id"], r["plot_code"],
            float(r["altitude"]) if r["altitude"] else "",
            r["time_stamp"], r["map_sheet_code"],
            float(r["positional_accuracy"]) if r["positional_accuracy"] else "",
            r["longitude"], r["latitude"],
            r["site_code"], r["site_id"], r["specimen_count"],
        ])

    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ghasis_plots.csv"},
    )


@router.get("/geojson")
async def export_geojson(
    project_id: int | None = None,
    bbox: str | None = None,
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

    where = " WHERE " + " AND ".join(filters) if filters else ""

    rows = await fetch(
        f"""SELECT s.site_id, s.site_code,
                   ST_X(s.position::geometry) AS longitude,
                   ST_Y(s.position::geometry) AS latitude,
                   ARRAY_AGG(DISTINCT p.name) AS projects,
                   COUNT(DISTINCT pl.plot_id) AS plot_count
            FROM core.site s
            LEFT JOIN core.site_project sp ON s.site_id = sp.site_id
            LEFT JOIN core.project p ON sp.project_id = p.project_id
            LEFT JOIN core.plot pl ON s.site_id = pl.site_id
            {where}
            GROUP BY s.site_id, s.site_code, s.position
            ORDER BY s.site_id""",
        *params,
    )

    features = []
    for r in rows:
        if r["longitude"] is None or r["latitude"] is None:
            continue
        projects = [p for p in r["projects"] if p] if r["projects"] else []
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(r["longitude"]), float(r["latitude"])],
            },
            "properties": {
                "site_id": r["site_id"],
                "site_code": r["site_code"],
                "projects": ", ".join(projects),
                "plot_count": r["plot_count"],
            },
        })

    geojson = {
        "type": "FeatureCollection",
        "features": features,
    }

    import json
    return StreamingResponse(
        iter([json.dumps(geojson, indent=2)]),
        media_type="application/geo+json",
        headers={"Content-Disposition": "attachment; filename=ghasis_sites.geojson"},
    )
