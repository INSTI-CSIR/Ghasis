from fastapi import APIRouter, HTTPException, Query
from app.models import Specimen, SpecimenSummary, PhysChemResult, PhysChemObservation, \
    PhysChemProperty, PhysChemProcedure, UnitOfMeasure, DescResult, DescProperty, \
    ThesaurusTerm, TextResult, Paginated
from app.database import fetch, fetchrow

router = APIRouter(prefix="/specimens", tags=["Specimens"])


@router.get("", response_model=Paginated)
async def list_specimens(
    plot_id: int | None = None,
    site_id: int | None = None,
    search: str | None = Query(None, description="Search specimen code"),
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=1000),
):
    filters: list[str] = []
    params: list = []
    idx = 1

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

    if search:
        filters.append(f"sp.code ILIKE ${idx}")
        params.append(f"%{search}%")
        idx += 1

    where = " WHERE " + " AND ".join(filters) if filters else ""

    total = await fetchrow(f"SELECT COUNT(*) FROM core.specimen sp{where}", *params)
    total_count = total[0] if total else 0

    offset = (page - 1) * page_size
    params.extend([page_size, offset])
    rows = await fetch(
        f"""SELECT sp.specimen_id, sp.code, sp.plot_id, sp.upper_depth, sp.lower_depth,
                   sp.specimen_prep_process_id, sp.organisation_id
            FROM core.specimen sp{where}
            ORDER BY sp.upper_depth
            LIMIT ${idx} OFFSET ${idx+1}""",
        *params,
    )

    items = [SpecimenSummary(
        specimen_id=r["specimen_id"],
        code=r["code"],
        upper_depth=r["upper_depth"],
        lower_depth=r["lower_depth"],
    ) for r in rows]

    return Paginated(
        items=items, total=total_count, page=page, page_size=page_size,
        pages=max(1, -(-total_count // page_size)),
    )


@router.get("/{specimen_id}", response_model=Specimen)
async def get_specimen(specimen_id: int):
    row = await fetchrow(
        """SELECT sp.specimen_id, sp.code, sp.plot_id, sp.upper_depth, sp.lower_depth,
                  sp.specimen_prep_process_id, sp.organisation_id
           FROM core.specimen sp WHERE sp.specimen_id = $1""",
        specimen_id,
    )
    if not row:
        raise HTTPException(404, "Specimen not found")

    # Phys-chem results
    results = await fetch(
        """SELECT r.result_phys_chem_specimen_id, r.value, r.organisation_id,
                  o.observation_phys_chem_specimen_id, o.value_min, o.value_max,
                  p.property_phys_chem_id, p.label AS prop_label, p.uri AS prop_uri,
                  pr.procedure_phys_chem_id, pr.label AS proc_label, pr.uri AS proc_uri,
                  u.unit_of_measure_id, u.label AS unit_label, u.uri AS unit_uri
           FROM core.result_phys_chem_specimen r
           JOIN core.observation_phys_chem_specimen o
               ON r.observation_phys_chem_specimen_id = o.observation_phys_chem_specimen_id
           JOIN core.property_phys_chem p ON o.property_phys_chem_id = p.property_phys_chem_id
           JOIN core.procedure_phys_chem pr ON o.procedure_phys_chem_id = pr.procedure_phys_chem_id
           JOIN core.unit_of_measure u ON o.unit_of_measure_id = u.unit_of_measure_id
           WHERE r.specimen_id = $1
           ORDER BY p.label""",
        specimen_id,
    )

    # Descriptive results
    desc_results = await fetch(
        """SELECT prop.label AS prop_label, prop.uri AS prop_uri,
                  t.label AS thes_label, t.definition AS thes_def
           FROM core.result_desc_specimen r
           JOIN core.observation_desc_specimen o
               ON r.property_desc_specimen_id = o.property_desc_specimen_id
               AND r.thesaurus_desc_specimen_id = o.thesaurus_desc_specimen_id
           JOIN core.property_desc_specimen prop
               ON o.property_desc_specimen_id = prop.property_desc_specimen_id
           JOIN core.thesaurus_desc_specimen t
               ON o.thesaurus_desc_specimen_id = t.thesaurus_desc_specimen_id
           WHERE r.specimen_id = $1
           ORDER BY prop.label""",
        specimen_id,
    )

    # Text results
    text_results = await fetch(
        """SELECT r.result_text_specimen_id, p.label, r.value
           FROM core.result_text_specimen r
           JOIN core.observation_text_specimen o
               ON r.observation_text_specimen_id = o.observation_text_specimen_id
           JOIN core.property_text p ON o.property_text_id = p.property_text_id
           WHERE r.specimen_id = $1
           ORDER BY p.label""",
        specimen_id,
    )

    return Specimen(
        specimen_id=row["specimen_id"],
        code=row["code"],
        plot_id=row["plot_id"],
        upper_depth=row["upper_depth"],
        lower_depth=row["lower_depth"],
        specimen_prep_process_id=row["specimen_prep_process_id"],
        organisation_id=row["organisation_id"],
        phys_chem_results=[PhysChemResult(
            result_phys_chem_specimen_id=r["result_phys_chem_specimen_id"],
            value=float(r["value"]),
            organisation_id=r["organisation_id"],
            observation=PhysChemObservation(
                observation_phys_chem_specimen_id=r["observation_phys_chem_specimen_id"],
                value_min=float(r["value_min"]) if r["value_min"] else None,
                value_max=float(r["value_max"]) if r["value_max"] else None,
                property=PhysChemProperty(
                    property_phys_chem_id=r["property_phys_chem_id"],
                    label=r["prop_label"],
                    uri=r["prop_uri"],
                ),
                procedure=PhysChemProcedure(
                    procedure_phys_chem_id=r["procedure_phys_chem_id"],
                    label=r["proc_label"],
                    uri=r["proc_uri"],
                ),
                unit=UnitOfMeasure(
                    unit_of_measure_id=r["unit_of_measure_id"],
                    label=r["unit_label"],
                    uri=r["unit_uri"],
                ),
            ),
        ) for r in results],
        desc_results=[DescResult(
            property=DescProperty(property_desc_specimen_id=0, label=r["prop_label"], uri=r["prop_uri"]),
            thesaurus_term=ThesaurusTerm(
                thesaurus_desc_specimen_id=0, label=r["thes_label"], definition=r["thes_def"],
            ),
        ) for r in desc_results],
        text_results=[TextResult(
            result_text_specimen_id=r["result_text_specimen_id"],
            property_label=r["label"],
            value=r["value"],
        ) for r in text_results],
    )
