from fastapi import APIRouter, Query
from app.models import Paginated
from app.database import fetch, fetchrow

router = APIRouter(prefix="/results", tags=["Results"])


@router.get("/phys-chem", response_model=Paginated)
async def query_phys_chem_results(
    property_id: int | None = None,
    specimen_id: int | None = None,
    plot_id: int | None = None,
    site_id: int | None = None,
    project_id: int | None = None,
    depth_min: int | None = None,
    depth_max: int | None = None,
    value_min: float | None = None,
    value_max: float | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if property_id is not None:
        filters.append(f"o.property_phys_chem_id = ${idx}")
        params.append(property_id)
        idx += 1

    if specimen_id is not None:
        filters.append(f"r.specimen_id = ${idx}")
        params.append(specimen_id)
        idx += 1

    if plot_id is not None:
        filters.append(f"sp.plot_id = ${idx}")
        params.append(plot_id)
        idx += 1

    if site_id is not None:
        filters.append(
            f"sp.plot_id IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id = ${idx})"
        )
        params.append(site_id)
        idx += 1

    if project_id is not None:
        filters.append(
            f"sp.plot_id IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id IN "
            f"(SELECT sp2.site_id FROM core.site_project sp2 WHERE sp2.project_id = ${idx}))"
        )
        params.append(project_id)
        idx += 1

    if depth_min is not None:
        filters.append(f"sp.upper_depth >= ${idx}")
        params.append(depth_min)
        idx += 1

    if depth_max is not None:
        filters.append(f"sp.lower_depth <= ${idx}")
        params.append(depth_max)
        idx += 1

    if value_min is not None:
        filters.append(f"r.value >= ${idx}")
        params.append(value_min)
        idx += 1

    if value_max is not None:
        filters.append(f"r.value <= ${idx}")
        params.append(value_max)
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    from_clause = """FROM core.result_phys_chem_specimen r
                     JOIN core.observation_phys_chem_specimen o
                         ON r.observation_phys_chem_specimen_id = o.observation_phys_chem_specimen_id
                     JOIN core.specimen sp ON r.specimen_id = sp.specimen_id"""

    total = await fetchrow(f"SELECT COUNT(*) {from_clause}{where}", *params)
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT r.result_phys_chem_specimen_id, r.value, r.specimen_id,
                   sp.plot_id, sp.code AS specimen_code, sp.upper_depth, sp.lower_depth,
                   o.property_phys_chem_id, p.label AS property_label, p.uri AS property_uri,
                   o.procedure_phys_chem_id, pr.label AS procedure_label, pr.uri AS procedure_uri,
                   o.unit_of_measure_id, u.label AS unit_label, u.uri AS unit_uri
            {from_clause}
            JOIN core.property_phys_chem p ON o.property_phys_chem_id = p.property_phys_chem_id
            JOIN core.procedure_phys_chem pr ON o.procedure_phys_chem_id = pr.procedure_phys_chem_id
            JOIN core.unit_of_measure u ON o.unit_of_measure_id = u.unit_of_measure_id
            {where}
            ORDER BY r.result_phys_chem_specimen_id
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    items = [{
        "result_id": r["result_phys_chem_specimen_id"],
        "specimen_id": r["specimen_id"],
        "specimen_code": r["specimen_code"],
        "plot_id": r["plot_id"],
        "upper_depth": r["upper_depth"],
        "lower_depth": r["lower_depth"],
        "value": float(r["value"]),
        "property": {"id": r["property_phys_chem_id"], "label": r["property_label"], "uri": r["property_uri"]},
        "procedure": {"id": r["procedure_phys_chem_id"], "label": r["procedure_label"], "uri": r["procedure_uri"]},
        "unit": {"id": r["unit_of_measure_id"], "label": r["unit_label"], "uri": r["unit_uri"]},
    } for r in rows]

    return Paginated(
        items=items, total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )
