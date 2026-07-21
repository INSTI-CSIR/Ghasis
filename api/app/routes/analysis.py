from fastapi import APIRouter, Query
from app.models import Paginated
from app.database import fetch

router = APIRouter(prefix="/analysis", tags=["Analysis"])


@router.get("/stats")
async def property_stats(
    property_id: int = Query(..., description="Phys-chem property ID"),
    depth_min: int | None = None,
    depth_max: int | None = None,
    project_id: int | None = None,
):
    filters: list[str] = ["o.property_phys_chem_id = $1"]
    params: list = [property_id]
    idx = 2

    if depth_min is not None:
        filters.append(f"sp.upper_depth >= ${idx}")
        params.append(depth_min)
        idx += 1

    if depth_max is not None:
        filters.append(f"sp.lower_depth <= ${idx}")
        params.append(depth_max)
        idx += 1

    if project_id is not None:
        filters.append(
            f"sp.plot_id IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id IN "
            f"(SELECT sp2.site_id FROM core.site_project sp2 WHERE sp2.project_id = ${idx}))"
        )
        params.append(project_id)
        idx += 1

    where = " WHERE " + " AND ".join(filters)

    rows = await fetch(
        f"""SELECT s.site_id, s.site_code,
                   r.value,
                   sp.upper_depth, sp.lower_depth
            FROM core.result_phys_chem_specimen r
            JOIN core.observation_phys_chem_specimen o
                ON r.observation_phys_chem_specimen_id = o.observation_phys_chem_specimen_id
            JOIN core.specimen sp ON r.specimen_id = sp.specimen_id
            JOIN core.plot pl ON sp.plot_id = pl.plot_id
            JOIN core.site s ON pl.site_id = s.site_id
            {where}
            ORDER BY s.site_code, sp.upper_depth""",
        *params,
    )

    from collections import defaultdict
    import statistics

    site_data: dict[str, list[float]] = defaultdict(list)
    all_values: list[float] = []

    for r in rows:
        val = float(r["value"])
        code = r["site_code"] or str(r["site_id"])
        site_data[code].append(val)
        all_values.append(val)

    stats_items = []
    for site_code, values in sorted(site_data.items()):
        sorted_v = sorted(values)
        n = len(sorted_v)
        q1_idx = n // 4
        q3_idx = (3 * n) // 4
        stats_items.append({
            "site_code": site_code,
            "count": n,
            "mean": round(statistics.mean(values), 4),
            "median": round(statistics.median(values), 4),
            "stddev": round(statistics.stdev(values), 4) if n > 1 else 0.0,
            "min": round(min(values), 4),
            "max": round(max(values), 4),
            "q1": round(sorted_v[q1_idx], 4),
            "q3": round(sorted_v[q3_idx], 4),
        })

    overall = {}
    if all_values:
        sorted_all = sorted(all_values)
        n = len(sorted_all)
        overall = {
            "count": n,
            "mean": round(statistics.mean(all_values), 4),
            "median": round(statistics.median(all_values), 4),
            "stddev": round(statistics.stdev(all_values), 4) if n > 1 else 0.0,
            "min": round(min(all_values), 4),
            "max": round(max(all_values), 4),
            "q1": round(sorted_all[n // 4], 4),
            "q3": round(sorted_all[(3 * n) // 4], 4),
        }

    return {"overall": overall, "by_site": stats_items}


@router.get("/correlation")
async def property_correlation(
    property_id_a: int = Query(..., description="First phys-chem property ID"),
    property_id_b: int = Query(..., description="Second phys-chem property ID"),
    depth_min: int | None = None,
    depth_max: int | None = None,
    project_id: int | None = None,
):
    filters: list[str] = []
    params: list = []
    idx = 1

    if depth_min is not None:
        filters.append(f"a_sp.upper_depth >= ${idx}")
        params.append(depth_min)
        idx += 1

    if depth_max is not None:
        filters.append(f"a_sp.lower_depth <= ${idx}")
        params.append(depth_max)
        idx += 1

    if project_id is not None:
        filters.append(
            f"a_sp.plot_id IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id IN "
            f"(SELECT sp2.site_id FROM core.site_project sp2 WHERE sp2.project_id = ${idx}))"
        )
        params.append(project_id)
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    rows = await fetch(
        f"""SELECT a_r.specimen_id,
                   a_r.value AS value_a,
                   b_r.value AS value_b,
                   s.site_code,
                   a_sp.upper_depth
            FROM core.result_phys_chem_specimen a_r
            JOIN core.observation_phys_chem_specimen a_o
                ON a_r.observation_phys_chem_specimen_id = a_o.observation_phys_chem_specimen_id
            JOIN core.specimen a_sp ON a_r.specimen_id = a_sp.specimen_id
            JOIN core.result_phys_chem_specimen b_r
                ON a_r.specimen_id = b_r.specimen_id
            JOIN core.observation_phys_chem_specimen b_o
                ON b_r.observation_phys_chem_specimen_id = b_o.observation_phys_chem_specimen_id
            JOIN core.plot pl ON a_sp.plot_id = pl.plot_id
            JOIN core.site s ON pl.site_id = s.site_id
            WHERE a_o.property_phys_chem_id = ${idx}
              AND b_o.property_phys_chem_id = ${idx + 1}
              {('AND ' + ' AND '.join(filters)) if filters else ''}
            ORDER BY s.site_code, a_sp.upper_depth""",
        *params, property_id_a, property_id_b,
    )

    points = []
    for r in rows:
        points.append({
            "specimen_id": r["specimen_id"],
            "value_a": float(r["value_a"]),
            "value_b": float(r["value_b"]),
            "site_code": r["site_code"],
            "depth": r["upper_depth"],
        })

    import statistics
    if len(points) >= 2:
        vals_a = [p["value_a"] for p in points]
        vals_b = [p["value_b"] for p in points]
        mean_a = statistics.mean(vals_a)
        mean_b = statistics.mean(vals_b)
        cov = sum((a - mean_a) * (b - mean_b) for a, b in zip(vals_a, vals_b)) / (len(points) - 1)
        std_a = statistics.stdev(vals_a) if len(vals_a) > 1 else 1
        std_b = statistics.stdev(vals_b) if len(vals_b) > 1 else 1
        r_value = cov / (std_a * std_b) if std_a and std_b else 0
        corr = round(r_value, 4)
    else:
        corr = 0

    return {"correlation": corr, "count": len(points), "points": points}


@router.get("/descriptive")
async def descriptive_results(
    level: str = Query("plot", description="Level: plot, specimen, or element"),
    property_id: int | None = None,
    site_id: int | None = None,
    project_id: int | None = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    level_table_map = {
        "plot": ("core.result_desc_plot", "core.observation_desc_plot",
                 "core.property_desc_plot", "core.thesaurus_desc_plot",
                 "r.property_desc_plot_id", "r.thesaurus_desc_desc_plot_id",
                 "o.property_desc_plot_id", "o.thesaurus_desc_desc_plot_id",
                 "r.plot_id", "pl.plot_id", "plot_id",
                 "prop.property_desc_plot_id", "prop.label", "prop.uri",
                 "t.thesaurus_desc_desc_plot_id", "t.label", "t.definition", "t.uri"),
        "specimen": ("core.result_desc_specimen", "core.observation_desc_specimen",
                     "core.property_desc_specimen", "core.thesaurus_desc_specimen",
                     "r.property_desc_specimen_id", "r.thesaurus_desc_specimen_id",
                     "o.property_desc_specimen_id", "o.thesaurus_desc_specimen_id",
                     "r.specimen_id", "sp.specimen_id", "specimen_id",
                     "prop.property_desc_specimen_id", "prop.label", "prop.uri",
                     "t.thesaurus_desc_specimen_id", "t.label", "t.definition", "t.uri"),
    }

    if level not in level_table_map:
        level = "plot"

    t = level_table_map[level]
    filters: list[str] = []
    params: list = []
    idx = 1

    if site_id is not None:
        filters.append(
            f"{t[9]} IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id = ${idx})"
        )
        params.append(site_id)
        idx += 1

    if project_id is not None:
        filters.append(
            f"{t[9]} IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id IN "
            f"(SELECT sp2.site_id FROM core.site_project sp2 WHERE sp2.project_id = ${idx}))"
        )
        params.append(project_id)
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    count_row = await fetchrow(
        f"SELECT COUNT(*) FROM {t[0]} r{where}", *params
    )
    total_count = count_row[0] if count_row else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])

    rows = await fetch(
        f"""SELECT r.{t[4]} AS prop_id, prop.{t[12]} AS prop_label, prop.{t[13]} AS prop_uri,
                   r.{t[5]} AS thes_id, th.{t[15]} AS thes_label, th.{t[16]} AS thes_def, th.{t[17]} AS thes_uri,
                   s.site_code, pl.plot_code
            FROM {t[0]} r
            JOIN {t[1]} o ON r.{t[6]} = o.{t[6]} AND r.{t[7]} = o.{t[7]}
            JOIN {t[2]} prop ON o.{t[6]} = prop.{t[11]}
            JOIN {t[3]} th ON o.{t[7]} = th.{t[14]}
            JOIN core.plot pl ON {t[9]} = {t[10]}
            JOIN core.site s ON pl.site_id = s.site_id
            {where}
            ORDER BY prop.{t[12]}, th.{t[15]}
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    items = [{
        "property_label": r["prop_label"],
        "property_uri": r["prop_uri"],
        "thesaurus_label": r["thes_label"],
        "thesaurus_definition": r["thes_def"],
        "thesaurus_uri": r["thes_uri"],
        "site_code": r["site_code"],
        "plot_code": r["plot_code"],
    } for r in rows]

    return Paginated(
        items=items, total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/soil-types")
async def soil_type_distribution(
    classification: str = Query("fao", description="'fao' or 'ghana'"),
    project_id: int | None = None,
):
    if classification == "ghana":
        prop_table = "core.property_desc_plot"
        prop_match = "label ILIKE '%Ghana Soil Classification%'"
    else:
        prop_table = "core.property_desc_plot"
        prop_match = "label ILIKE '%FAO Soil Classification%'"

    filters: list[str] = []
    params: list = []
    idx = 1

    if project_id is not None:
        filters.append(
            f"r.plot_id IN (SELECT p.plot_id FROM core.plot p WHERE p.site_id IN "
            f"(SELECT sp2.site_id FROM core.site_project sp2 WHERE sp2.project_id = ${idx}))"
        )
        params.append(project_id)
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    rows = await fetch(
        f"""SELECT t.label AS soil_type, COUNT(*) AS count
            FROM core.result_desc_plot r
            JOIN core.observation_desc_plot o
                ON r.property_desc_plot_id = o.property_desc_plot_id
                AND r.thesaurus_desc_desc_plot_id = o.thesaurus_desc_desc_plot_id
            JOIN {prop_table} prop ON o.property_desc_plot_id = prop.property_desc_plot_id
            JOIN core.thesaurus_desc_plot t ON o.thesaurus_desc_desc_plot_id = t.thesaurus_desc_desc_plot_id
            {where} {'AND' if where else 'WHERE'} {prop_match}
            GROUP BY t.label
            ORDER BY count DESC""",
        *params,
    )

    items = [{"soil_type": r["soil_type"], "count": r["count"]} for r in rows]
    return {"classification": classification, "items": items}
