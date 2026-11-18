import json
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pydeck as pdk
import streamlit as st

st.set_page_config(
    page_title="GhaSIS Fertility Atlas",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

GHANA_GEOJSON = Path(__file__).parent / "assets" / "ghana.geojson"
GHANA_REGIONS_GEOJSON = Path(__file__).parent / "assets" / "ghana_regions.geojson"
GHANA_CENTER = {"latitude": 7.75, "longitude": -1.05, "zoom": 6.4}
LIGHT_MAP_STYLE = pdk.map_styles.CARTO_LIGHT
FERTILITY_COLORS = [
    (253, 224, 199),
    (255, 241, 184),
    (217, 240, 194),
    (168, 230, 207),
    (103, 203, 119),
    (36, 150, 121),
]
FERTILITY_HEX = ["#FDE0C7", "#FFF1B8", "#D9F0C2", "#A8E6CF", "#67CB77", "#249679"]
FERTILITY_INDICATORS = {
    62: ("Soil pH", "optimum"),
    75: ("Organic matter", "high"),
    71: ("Organic carbon", "high"),
    72: ("Total nitrogen", "high"),
    23: ("Available phosphorus", "high"),
    27: ("Available potassium", "high"),
    70: ("Base saturation", "high"),
    69: ("Cation exchange capacity", "high"),
    67: ("Exchangeable potassium", "high"),
    64: ("Exchangeable calcium", "high"),
}
DEFAULT_INDICATORS = [62, 75, 71, 72, 23, 27, 70, 69]
PH_PROPERTY_ID = 62
PH_STOPS = [
    (4.0, (247, 183, 163)),
    (5.5, (253, 216, 161)),
    (6.5, (191, 232, 201)),
    (7.5, (169, 216, 240)),
    (8.5, (201, 184, 234)),
    (10.0, (177, 156, 214)),
]
PH_LEGEND = [
    ("#F7B7A3", "<5.5 acidic"),
    ("#FDD8A1", "5.5-6.5"),
    ("#BFE8C9", "6.5-7.5"),
    ("#A9D8F0", "7.5-8.5"),
    ("#C9B8EA", ">8.5 alkaline"),
]

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    div[data-testid="stMetric"] {background: #FFFFFF; border: 1px solid #D7EBE3; border-radius: 14px; padding: 14px 18px; box-shadow: 0 2px 10px rgba(22,130,111,0.07);}
    .stCaption {color: #4A7066;}
    </style>
    """,
    unsafe_allow_html=True,
)

API_BASE = st.sidebar.text_input("API URL", value="http://localhost:8000", key="api_base")

st.sidebar.divider()
page = st.sidebar.radio(
    "Navigate",
    ["Fertility Map", "pH Map", "Overview", "Explorer", "Soil Analysis", "Advanced Analysis", "Export"],
    index=0,
)

st.sidebar.divider()
PAGE_SIZE = st.sidebar.select_slider(
    "Records per page",
    options=[25, 50, 100, 250, 500, 1000],
    value=100,
    key="page_size",
)


def api_get(path: str, params: dict | list | None = None):
    try:
        r = httpx.get(f"{API_BASE}{path}", params=params, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API error: {e}")
        return None


@st.cache_data(show_spinner=False)
def load_ghana_geojson():
    with open(GHANA_GEOJSON, encoding="utf-8") as f:
        return json.load(f)


@st.cache_data(show_spinner=False)
def load_ghana_regions():
    with open(GHANA_REGIONS_GEOJSON, encoding="utf-8") as f:
        return json.load(f)


def point_in_ring(x, y, ring):
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def region_for_point(lon, lat, regions):
    best_name = "Ghana"
    best_distance = None
    for feature in regions:
        geometry = feature["geometry"]
        polygons = (
            [geometry["coordinates"]]
            if geometry["type"] == "Polygon"
            else geometry["coordinates"]
        )
        for polygon in polygons:
            rings = polygon
            if rings and point_in_ring(lon, lat, rings[0]):
                return feature["properties"]["name"]
            outer = rings[0] if rings else []
            if outer:
                cx = sum(p[0] for p in outer) / len(outer)
                cy = sum(p[1] for p in outer) / len(outer)
                distance = (cx - lon) ** 2 + (cy - lat) ** 2
                if best_distance is None or distance < best_distance:
                    best_distance = distance
                    best_name = feature["properties"]["name"]
    return best_name


def ghana_boundary_layer():
    return pdk.Layer(
        "GeoJsonLayer",
        data=load_ghana_geojson(),
        stroked=True,
        filled=True,
        get_fill_color=[225, 245, 238, 40],
        get_line_color=[22, 130, 111, 220],
        line_width_min_pixels=2,
        pickable=False,
    )


def ghana_regions_layer():
    return pdk.Layer(
        "GeoJsonLayer",
        data=load_ghana_regions(),
        stroked=True,
        filled=False,
        get_line_color=[82, 158, 142, 150],
        line_width_min_pixels=1,
        pickable=False,
    )


def fertility_color(value):
    if pd.isna(value):
        return [222, 230, 227, 160]
    stops = np.array(FERTILITY_COLORS, dtype=float)
    positions = np.linspace(0, 100, len(stops))
    v = float(np.clip(value, 0, 100))
    r, g, b = (int(np.interp(v, positions, stops[:, i])) for i in range(3))
    return [r, g, b, 215]


def ph_color(value):
    if pd.isna(value):
        return [235, 238, 237, 170]
    stops = np.array([[p, *c] for p, c in PH_STOPS], dtype=float)
    positions = stops[:, 0]
    colors = stops[:, 1:]
    v = float(np.clip(value, positions[0], positions[-1]))
    r, g, b = (int(np.interp(v, positions, colors[:, i])) for i in range(3))
    return [r, g, b, 215]


def ph_class(value):
    if pd.isna(value):
        return "No data"
    if value < 5.5:
        return "Strongly acidic"
    if value < 6.5:
        return "Moderately acidic"
    if value <= 7.5:
        return "Near neutral"
    if value <= 8.5:
        return "Mildly alkaline"
    return "Alkaline"


def site_label(row):
    code = row.get("site_code")
    if isinstance(code, str) and code.strip():
        return code
    return f"Site {row['site_id']}"


def indicator_score(values, direction):
    values = pd.to_numeric(values, errors="coerce").astype(float)
    if direction == "optimum":
        deviation = np.maximum(np.maximum(0, 6.0 - values), values - 7.0)
        return (1 - np.minimum(deviation / 3.0, 1)).clip(0, 1)
    std = values.std(ddof=0)
    if not std or np.isnan(std):
        return pd.Series(0.5, index=values.index)
    z = ((values - values.mean()) / std).clip(-2.5, 2.5)
    return ((z + 2.5) / 5).clip(0, 1)


def kpi_card(label, value, background, border, accent):
    return (
        f"<div style='background:{background};border:1px solid {border};border-radius:16px;"
        f"padding:16px 18px;box-shadow:0 3px 12px rgba(22,130,111,0.08);'>"
        f"<div style='font-size:12px;letter-spacing:0.06em;text-transform:uppercase;"
        f"color:#4A7066;font-weight:700;'>{label}</div>"
        f"<div style='font-size:30px;font-weight:800;color:{accent};margin-top:6px;'>{value}</div>"
        f"</div>"
    )


def fertility_popup(row, indicators):
    lines = [
        row["label"],
        row["region"],
        f"Fertility index: {row['fertility_index']:.1f} / 100",
        f"Location: {row['latitude']:.5f}, {row['longitude']:.5f}",
    ]
    for pid in indicators:
        if pid in row.index and pd.notna(row[pid]):
            lines.append(f"{FERTILITY_INDICATORS[pid][0]}: {row[pid]:.2f}")
    lines.append(f"Samples: {int(row['samples'])}")
    return "\n".join(lines)


if page == "Fertility Map":
    st.title("Ghana Fertility Atlas")
    st.caption("Relative soil fertility from measured properties at each sampled location")

    props_data = api_get("/properties/phys-chem", {"page_size": 1000})
    prop_labels = {
        item["property_phys_chem_id"]: item["label"]
        for item in (props_data or {}).get("items", [])
    }
    options = [pid for pid in FERTILITY_INDICATORS if pid in prop_labels]
    if not options:
        options = list(FERTILITY_INDICATORS)

    selected = st.multiselect(
        "Fertility indicators",
        options=options,
        default=[pid for pid in DEFAULT_INDICATORS if pid in options],
        format_func=lambda pid: prop_labels.get(pid, FERTILITY_INDICATORS[pid][0]),
        key="fertility_indicators",
    )
    depth_range = st.slider("Sampling depth (cm)", 0, 200, (0, 30), key="fertility_depth")

    if not selected:
        st.info("Select at least one fertility indicator to build the map.")
    else:
        params = [("property_ids", pid) for pid in selected]
        params.append(("depth_min", depth_range[0]))
        params.append(("depth_max", depth_range[1]))
        rows = api_get("/analysis/fertility-sites", params)

        if rows:
            raw = pd.DataFrame(rows)
            meta = (
                raw.groupby("site_id")
                .agg(
                    site_code=("site_code", "first"),
                    latitude=("latitude", "first"),
                    longitude=("longitude", "first"),
                    sample_count=("sample_count", "sum"),
                )
                .reset_index()
            )
            values = raw.pivot_table(
                index="site_id", columns="property_id", values="mean_value", aggfunc="mean"
            )
            wide = meta.merge(values, on="site_id", how="left")
            wide = wide.dropna(subset=["latitude", "longitude"])

            score_cols = []
            for pid in selected:
                if pid in wide.columns:
                    label, direction = FERTILITY_INDICATORS[pid]
                    score_col = f"score_{pid}"
                    wide[score_col] = indicator_score(wide[pid], direction)
                    score_cols.append(score_col)

            if not score_cols or wide.empty:
                st.info("No measurements with coordinates for the selected indicators.")
            else:
                wide["fertility_index"] = (
                    wide[score_cols].mean(axis=1, skipna=True) * 100
                ).round(1)
                wide["indicator_count"] = wide[score_cols].notna().sum(axis=1)
                wide["color"] = wide["fertility_index"].apply(fertility_color)
                wide["label"] = wide.apply(site_label, axis=1)
                wide["samples"] = wide["sample_count"].astype(int)
                regions = load_ghana_regions()["features"]
                wide["region"] = [
                    region_for_point(lon, lat, regions)
                    for lon, lat in zip(wide["longitude"], wide["latitude"])
                ]
                region_options = ["All regions"] + sorted(wide["region"].unique())
                region_filter = st.selectbox("Region", region_options, key="fertility_region")
                if region_filter != "All regions":
                    wide = wide[wide["region"] == region_filter]

                if wide.empty:
                    st.info("No mapped sites in this region.")
                else:
                    wide["popup"] = wide.apply(
                        lambda row: fertility_popup(row, selected), axis=1
                    )
                    map_df = wide[[
                        "longitude",
                        "latitude",
                        "color",
                        "label",
                        "region",
                        "popup",
                    ]]

                    k1, k2, k3, k4 = st.columns(4)
                    with k1:
                        st.markdown(
                            kpi_card(
                                "Mapped sites",
                                len(wide),
                                "#E4F7F1",
                                "#BFE6D9",
                                "#16826F",
                            ),
                            unsafe_allow_html=True,
                        )
                    with k2:
                        st.markdown(
                            kpi_card(
                                "Mean index",
                                f"{wide['fertility_index'].mean():.1f}",
                                "#FFF3D6",
                                "#F3DDA6",
                                "#A96A0B",
                            ),
                            unsafe_allow_html=True,
                        )
                    with k3:
                        st.markdown(
                            kpi_card(
                                "High potential sites",
                                int((wide["fertility_index"] >= 66).sum()),
                                "#E8F7D8",
                                "#CFEBB4",
                                "#4A8527",
                            ),
                            unsafe_allow_html=True,
                        )
                    with k4:
                        st.markdown(
                            kpi_card(
                                "Measurements",
                                int(wide["sample_count"].sum()),
                                "#E6F1FF",
                                "#C6DFF7",
                                "#2B6FA8",
                            ),
                            unsafe_allow_html=True,
                        )

                    st.subheader("Country fertility map")
                    st.pydeck_chart(
                        pdk.Deck(
                            map_style=LIGHT_MAP_STYLE,
                            initial_view_state=pdk.ViewState(**GHANA_CENTER),
                            layers=[
                                ghana_boundary_layer(),
                                ghana_regions_layer(),
                                pdk.Layer(
                                    "ScatterplotLayer",
                                    data=map_df,
                                    get_position=["longitude", "latitude"],
                                    get_radius=9000,
                                    radius_min_pixels=7,
                                    radius_max_pixels=26,
                                    get_fill_color="color",
                                    get_line_color=[255, 255, 255, 235],
                                    stroked=True,
                                    line_width_min_pixels=1,
                                    pickable=True,
                                    auto_highlight=True,
                                ),
                            ],
                            tooltip={"text": "{popup}"},
                        ),
                        use_container_width=True,
                    )
                    swatches = "".join(
                        f"<span style='display:inline-block;width:46px;height:14px;border-radius:7px;background:{c};margin-right:2px;'></span>"
                        for c in FERTILITY_HEX
                    )
                    st.markdown(
                        f"<div style='display:flex;align-items:center;gap:8px;color:#4A7066;font-size:13px;'>"
                        f"<strong>Lower</strong>{swatches}<strong>Higher</strong></div>",
                        unsafe_allow_html=True,
                    )
                    st.caption(
                        "The index is a relative score (0-100) from the selected properties, "
                        "normalised across mapped sites. It is not an agronomic fertility classification. "
                        "Country boundary: Natural Earth (public domain). Regions: geoBoundaries / "
                        "OpenStreetMap (CC BY-SA 2.0)."
                    )

                    with st.expander("Site fertility table"):
                        display = pd.DataFrame(
                            {
                                "Site": wide["label"],
                                "Region": wide["region"],
                                "Fertility index": wide["fertility_index"],
                                "Indicators": wide["indicator_count"],
                                "Samples": wide["samples"],
                                "Latitude": wide["latitude"].round(5),
                                "Longitude": wide["longitude"].round(5),
                            }
                        )
                        for pid in selected:
                            if pid in wide.columns:
                                display[FERTILITY_INDICATORS[pid][0]] = wide[pid].round(2)
                        st.dataframe(
                            display.sort_values("Fertility index", ascending=False),
                            use_container_width=True,
                            hide_index=True,
                        )
        else:
            st.info("No fertility results available for this selection.")


if page == "pH Map":
    st.title("Ghana Soil pH Map")
    st.caption("Regional pH choropleth with every sampled location overlayed")

    ph_depth = st.slider("Sampling depth (cm)", 0, 200, (0, 30), key="ph_depth")
    rows = api_get("/analysis/fertility-sites", [
        ("property_ids", PH_PROPERTY_ID),
        ("depth_min", ph_depth[0]),
        ("depth_max", ph_depth[1]),
    ])

    if not rows:
        st.info("No pH results available for this depth range.")
    else:
        ph_df = pd.DataFrame(rows).dropna(
            subset=["latitude", "longitude", "mean_value"]
        )
        if ph_df.empty:
            st.info("No pH sites with coordinates for this depth range.")
        else:
            regions = load_ghana_regions()
            ph_df["region"] = [
                region_for_point(lon, lat, regions["features"])
                for lon, lat in zip(ph_df["longitude"], ph_df["latitude"])
            ]
            ph_df["label"] = ph_df.apply(site_label, axis=1)
            ph_df["ph_class"] = ph_df["mean_value"].apply(ph_class)
            ph_df["color"] = ph_df["mean_value"].apply(ph_color)
            ph_df["tooltip"] = ph_df.apply(
                lambda row: (
                    f"{row['label']}\n{row['region']}\n"
                    f"pH: {row['mean_value']:.2f} ({row['ph_class']})\n"
                    f"Location: {row['latitude']:.5f}, {row['longitude']:.5f}"
                ),
                axis=1,
            )
            map_df = ph_df[[
                "longitude",
                "latitude",
                "color",
                "tooltip",
            ]]

            choropleth = {"type": "FeatureCollection", "features": []}
            region_summary = []
            for feature in regions["features"]:
                name = feature["properties"]["name"]
                subset = ph_df[ph_df["region"] == name]
                mean_ph = subset["mean_value"].mean() if not subset.empty else np.nan
                count = int(len(subset))
                choropleth["features"].append({
                    "type": "Feature",
                    "properties": {
                        "region": name,
                        "mean_ph": None if pd.isna(mean_ph) else round(float(mean_ph), 2),
                        "site_count": count,
                        "ph_class": ph_class(mean_ph),
                        "color": ph_color(mean_ph),
                        "tooltip": (
                            f"{name}\nMean pH: {mean_ph:.2f}\n"
                            f"Class: {ph_class(mean_ph)}\nSites: {count}"
                        ) if pd.notna(mean_ph) else f"{name}\nNo pH data",
                    },
                    "geometry": feature["geometry"],
                })
                region_summary.append({
                    "Region": name,
                    "Mean pH": None if pd.isna(mean_ph) else round(float(mean_ph), 2),
                    "Class": ph_class(mean_ph),
                    "Sites": count,
                })

            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.markdown(
                    kpi_card("Sites sampled", len(ph_df), "#E4F7F1", "#BFE6D9", "#16826F"),
                    unsafe_allow_html=True,
                )
            with k2:
                st.markdown(
                    kpi_card(
                        "Mean pH",
                        f"{ph_df['mean_value'].mean():.2f}",
                        "#FFF3D6",
                        "#F3DDA6",
                        "#A96A0B",
                    ),
                    unsafe_allow_html=True,
                )
            with k3:
                near_neutral = int(ph_df["mean_value"].between(6.5, 7.5).sum())
                st.markdown(
                    kpi_card(
                        "Near-neutral sites",
                        near_neutral,
                        "#E8F7D8",
                        "#CFEBB4",
                        "#4A8527",
                    ),
                    unsafe_allow_html=True,
                )
            with k4:
                covered = sum(1 for row in region_summary if row["Sites"] > 0)
                st.markdown(
                    kpi_card("Regions covered", covered, "#E6F1FF", "#C6DFF7", "#2B6FA8"),
                    unsafe_allow_html=True,
                )

            st.subheader("Regional pH choropleth")
            st.pydeck_chart(
                pdk.Deck(
                    map_style=LIGHT_MAP_STYLE,
                    initial_view_state=pdk.ViewState(**GHANA_CENTER),
                    layers=[
                        pdk.Layer(
                            "GeoJsonLayer",
                            data=choropleth,
                            filled=True,
                            stroked=True,
                            get_fill_color="properties.color",
                            get_line_color=[255, 255, 255, 235],
                            line_width_min_pixels=1,
                            pickable=True,
                            auto_highlight=True,
                        ),
                        pdk.Layer(
                            "ScatterplotLayer",
                            data=map_df,
                            get_position=["longitude", "latitude"],
                            get_radius=6500,
                            radius_min_pixels=5,
                            radius_max_pixels=18,
                            get_fill_color="color",
                            get_line_color=[255, 255, 255, 240],
                            stroked=True,
                            line_width_min_pixels=1,
                            pickable=True,
                            auto_highlight=True,
                        ),
                    ],
                    tooltip={"text": "{tooltip}"},
                ),
                use_container_width=True,
            )
            legend_items = "".join(
                f"<div style='display:flex;align-items:center;gap:6px;margin-right:16px;"
                f"font-size:12px;color:#4A7066;'>"
                f"<span style='display:inline-block;width:28px;height:12px;border-radius:6px;background:{colour};'></span>"
                f"{label}</div>"
                for colour, label in PH_LEGEND
            )
            st.markdown(
                f"<div style='display:flex;flex-wrap:wrap;align-items:center;gap:8px;'>"
                f"{legend_items}</div>",
                unsafe_allow_html=True,
            )
            st.caption(
                "Regions are shaded by mean sampled pH and markers show individual sites. "
                "Regions: geoBoundaries / OpenStreetMap (CC BY-SA 2.0)."
            )

            st.subheader("Mean pH by region")
            st.dataframe(
                pd.DataFrame(region_summary).sort_values("Mean pH", na_position="last"),
                use_container_width=True,
                hide_index=True,
            )

            with st.expander("Site pH readings"):
                site_table = pd.DataFrame({
                    "Site": ph_df["label"],
                    "Region": ph_df["region"],
                    "pH": ph_df["mean_value"].round(2),
                    "Class": ph_df["ph_class"],
                    "Latitude": ph_df["latitude"].round(5),
                    "Longitude": ph_df["longitude"].round(5),
                })
                st.dataframe(
                    site_table.sort_values("pH"),
                    use_container_width=True,
                    hide_index=True,
                )


# ── Overview ──────────────────────────────────────────────────────────────────
elif page == "Overview":
    st.title("GhaSIS Dashboard")
    st.caption("Ghana Soil Information System")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        data = api_get("/projects")
        c1.metric("Projects", data["total"] if data else "–")
    with c2:
        data = api_get("/sites", {"page_size": 1})
        c2.metric("Sites", data["total"] if data else "–")
    with c3:
        data = api_get("/plots", {"page_size": 1})
        c3.metric("Plots", data["total"] if data else "–")
    with c4:
        data = api_get("/specimens", {"page_size": 1})
        c4.metric("Specimens", data["total"] if data else "–")

    st.divider()

    st.subheader("Site Map")

    sites_data = api_get("/sites", {"page_size": PAGE_SIZE})
    if sites_data and sites_data["items"]:
        df = pd.DataFrame(sites_data["items"])
        df = df.dropna(subset=["latitude", "longitude"])
        df["label"] = df.apply(site_label, axis=1)

        st.pydeck_chart(
            pdk.Deck(
                map_style=LIGHT_MAP_STYLE,
                initial_view_state=pdk.ViewState(**GHANA_CENTER),
                layers=[
                    ghana_boundary_layer(),
                    ghana_regions_layer(),
                    pdk.Layer(
                        "ScatterplotLayer",
                        data=df,
                        get_position=["longitude", "latitude"],
                        get_radius=700,
                        radius_min_pixels=5,
                        radius_max_pixels=16,
                        get_fill_color=[22, 160, 130, 190],
                        get_line_color=[255, 255, 255, 230],
                        stroked=True,
                        line_width_min_pixels=1,
                        pickable=True,
                        auto_highlight=True,
                    ),
                ],
                tooltip={"text": "{label}"},
            ),
            use_container_width=True,
        )
        st.caption(f"Showing {len(df)} of {sites_data['total']} sites")
    else:
        st.info("No sites to display")


# ── Explorer ──────────────────────────────────────────────────────────────────
elif page == "Explorer":
    st.title("Data Explorer")

    tab1, tab2, tab3, tab4 = st.tabs(["Projects", "Sites", "Plots", "Specimens"])

    with tab1:
        st.subheader("Projects")
        search = st.text_input("Search projects", key="proj_search")
        params = {"page_size": PAGE_SIZE}
        if search:
            params["search"] = search
        data = api_get("/projects", params)
        if data and data["items"]:
            st.dataframe(pd.DataFrame(data["items"]), use_container_width=True, hide_index=True)

            sel = st.selectbox(
                "Select project for detail",
                options=[(p["project_id"], p["name"]) for p in data["items"]],
                format_func=lambda x: x[1],
                key="proj_sel",
            )
            if sel:
                detail = api_get(f"/projects/{sel[0]}")
                if detail:
                    st.write(f"**{detail['name']}** — {len(detail['sites'])} sites")
                    if detail["sites"]:
                        st.dataframe(pd.DataFrame(detail["sites"]), use_container_width=True, hide_index=True)
        else:
            st.info("No projects found")

    with tab2:
        st.subheader("Sites")
        search = st.text_input("Search site codes", key="site_search")
        project_id = st.number_input("Filter by project ID", min_value=1, step=1, key="site_proj_filter")
        params = {"page_size": PAGE_SIZE}
        if search:
            params["search"] = search
        if project_id:
            params["project_id"] = int(project_id)
        data = api_get("/sites", params)
        if data and data["items"]:
            st.dataframe(pd.DataFrame(data["items"]), use_container_width=True, hide_index=True)
            st.caption(f"Showing {len(data['items'])} of {data['total']} sites")

            site_ids = [s["site_id"] for s in data["items"]]
            sel_id = st.selectbox("Select site for detail", options=site_ids, key="site_sel")
            if sel_id:
                detail = api_get(f"/sites/{sel_id}")
                if detail:
                    st.write(f"**Site {detail['site_code'] or detail['site_id']}** — {len(detail['plots'])} plots")
                    if detail["plots"]:
                        st.dataframe(pd.DataFrame(detail["plots"]), use_container_width=True, hide_index=True)
        else:
            st.info("No sites found")

    with tab3:
        st.subheader("Plots")
        search = st.text_input("Search plot codes", key="plot_search")
        site_id = st.number_input("Filter by site ID", min_value=1, step=1, key="plot_site_filter")
        params = {"page_size": PAGE_SIZE}
        if search:
            params["search"] = search
        if site_id:
            params["site_id"] = int(site_id)
        data = api_get("/plots", params)
        if data and data["items"]:
            st.dataframe(pd.DataFrame(data["items"]), use_container_width=True, hide_index=True)
            st.caption(f"Showing {len(data['items'])} of {data['total']} plots")

            plot_ids = [p["plot_id"] for p in data["items"]]
            sel_id = st.selectbox("Select plot for detail", options=plot_ids, key="plot_sel")
            if sel_id:
                detail = api_get(f"/plots/{sel_id}")
                if detail:
                    c1, c2 = st.columns(2)
                    c1.write(f"**Plot {detail['plot_code'] or detail['plot_id']}**")
                    c2.write(f"**Altitude:** {detail.get('altitude', '–')} m")
                    if detail["specimens"]:
                        st.write(f"**{len(detail['specimens'])} specimens:**")
                        st.dataframe(pd.DataFrame(detail["specimens"]), use_container_width=True, hide_index=True)
                    if detail["profiles"]:
                        st.write(f"**{len(detail['profiles'])} profiles:**")
                        st.dataframe(pd.DataFrame(detail["profiles"]), use_container_width=True, hide_index=True)
        else:
            st.info("No plots found")

    with tab4:
        st.subheader("Specimens")
        search = st.text_input("Search specimen codes", key="spec_search")
        plot_id = st.number_input("Filter by plot ID", min_value=1, step=1, key="spec_plot_filter")
        params = {"page_size": PAGE_SIZE}
        if search:
            params["search"] = search
        if plot_id:
            params["plot_id"] = int(plot_id)
        data = api_get("/specimens", params)
        if data and data["items"]:
            st.dataframe(pd.DataFrame(data["items"]), use_container_width=True, hide_index=True)
            st.caption(f"Showing {len(data['items'])} of {data['total']} specimens")

            sel_id = st.selectbox("Select specimen", options=[s["specimen_id"] for s in data["items"]], key="spec_sel")
            if sel_id:
                detail = api_get(f"/specimens/{sel_id}")
                if detail:
                    col1, col2, col3 = st.columns(3)
                    col1.write(f"**Code:** {detail['code']}")
                    col2.write(f"**Depth:** {detail['upper_depth']}–{detail['lower_depth']} cm")
                    col3.write(f"**Results:** {len(detail['phys_chem_results'])}")

                    if detail["phys_chem_results"]:
                        records = []
                        for r in detail["phys_chem_results"]:
                            records.append({
                                "Property": r["observation"]["property"]["label"],
                                "Procedure": r["observation"]["procedure"]["label"],
                                "Unit": r["observation"]["unit"]["label"],
                                "Value": r["value"],
                            })
                        st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)

                    if detail["desc_results"]:
                        with st.expander("Descriptive Results"):
                            records = [{"Property": r["property"]["label"], "Term": r["thesaurus_term"]["label"]} for r in detail["desc_results"]]
                            st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)

                    if detail["text_results"]:
                        with st.expander("Text Results"):
                            records = [{"Property": r["property_label"], "Value": r["value"]} for r in detail["text_results"]]
                            st.dataframe(pd.DataFrame(records), use_container_width=True, hide_index=True)
        else:
            st.info("No specimens found")


# ── Soil Analysis ─────────────────────────────────────────────────────────────
elif page == "Soil Analysis":
    st.title("Soil Property Analysis")

    props_data = api_get("/properties/phys-chem", {"page_size": PAGE_SIZE})
    properties = props_data["items"] if props_data else []
    prop_map = {p["label"]: p["property_phys_chem_id"] for p in properties}

    col1, col2 = st.columns(2)
    with col1:
        selected_prop = st.selectbox("Soil property", options=sorted(prop_map.keys()), key="sa_prop")
    with col2:
        depth_range = st.slider("Depth range (cm)", 0, 200, (0, 50), key="sa_depth")

    if selected_prop:
        prop_id = prop_map[selected_prop]
        data = api_get("/results/phys-chem", {
            "property_id": prop_id,
            "depth_min": depth_range[0],
            "depth_max": depth_range[1],
            "page_size": PAGE_SIZE,
        })

        if data and data["items"]:
            df = pd.DataFrame(data["items"])
            st.caption(f"{len(df)} results for **{selected_prop}** at {depth_range[0]}–{depth_range[1]} cm")

            tab_chart, tab_dist, tab_box = st.tabs(["Values by Site", "Distribution", "Box Plot"])

            with tab_chart:
                if "site_code" not in df.columns:
                    specimens = []
                    for _, row in df.iterrows():
                        spec = api_get(f"/specimens/{row['specimen_id']}")
                        if spec:
                            specimens.append(spec)
                    if specimens:
                        plot_df = pd.DataFrame([{
                            "specimen_id": s["specimen_id"],
                            "code": s["code"],
                        } for s in specimens])
                        df = df.merge(plot_df, on="specimen_id", how="left")

                if "site_code" in df.columns:
                    site_avg = df.groupby("site_code")["value"].mean().reset_index().sort_values("value", ascending=False)
                    fig = px.bar(site_avg, x="site_code", y="value", title=f"Mean {selected_prop} by Site")
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    fig = px.bar(df, x="specimen_code", y="value", title=f"{selected_prop} values")
                    fig.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig, use_container_width=True)

            with tab_dist:
                fig = px.histogram(df, x="value", nbins=30, title=f"Distribution of {selected_prop}")
                fig.update_layout(xaxis_title=f"{selected_prop} value", yaxis_title="Count")
                st.plotly_chart(fig, use_container_width=True)

            with tab_box:
                if "upper_depth" in df.columns:
                    df["depth_bin"] = pd.cut(df["upper_depth"], bins=[0, 10, 20, 30, 50, 100, 200], labels=["0-10", "10-20", "20-30", "30-50", "50-100", "100-200"])
                    fig = px.box(df, x="depth_bin", y="value", title=f"{selected_prop} by Depth")
                    fig.update_layout(xaxis_title="Depth (cm)", yaxis_title="Value")
                    st.plotly_chart(fig, use_container_width=True)

            with st.expander("Raw data"):
                st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No results for this selection")


# ── Advanced Analysis ─────────────────────────────────────────────────────────
elif page == "Advanced Analysis":
    st.title("Advanced Analysis")

    props_data = api_get("/properties/phys-chem", {"page_size": PAGE_SIZE})
    properties = props_data["items"] if props_data else []
    prop_map = {p["label"]: p["property_phys_chem_id"] for p in properties}

    atab1, atab2, atab3, atab4, atab5 = st.tabs([
        "Correlation", "Multi-Property Comparison",
        "Statistical Summary", "Heatmap Map", "Soil Types",
    ])

    # ── Tab 1: Correlation ────────────────────────────────────────────────────
    with atab1:
        st.subheader("Property Correlation")
        st.caption("Compare two soil properties across specimens")

        col1, col2 = st.columns(2)
        with col1:
            prop_a = st.selectbox("Property A", options=sorted(prop_map.keys()), key="corr_a")
        with col2:
            prop_b = st.selectbox("Property B", options=sorted(prop_map.keys()),
                                  index=min(1, len(prop_map) - 1), key="corr_b")

        depth_range = st.slider("Depth range (cm)", 0, 200, (0, 100), key="corr_depth")

        if prop_a and prop_b and prop_a != prop_b:
            result = api_get("/analysis/correlation", {
                "property_id_a": prop_map[prop_a],
                "property_id_b": prop_map[prop_b],
                "depth_min": depth_range[0],
                "depth_max": depth_range[1],
            })
            if result and result["points"]:
                corr = result["correlation"]
                count = result["count"]

                c1, c2 = st.columns(2)
                c1.metric("Pearson r", f"{corr:.4f}")
                c2.metric("Sample size", count)

                pts = pd.DataFrame(result["points"])

                fig = px.scatter(
                    pts, x="value_a", y="value_b",
                    color="site_code",
                    title=f"{prop_a} vs {prop_b} (r = {corr:.4f})",
                    labels={"value_a": prop_a, "value_b": prop_b, "site_code": "Site"},
                    hover_data=["depth", "specimen_id"],
                )

                if len(pts) >= 2:
                    x_range = np.linspace(pts["value_a"].min(), pts["value_a"].max(), 100)
                    mean_a = pts["value_a"].mean()
                    mean_b = pts["value_b"].mean()
                    std_a = pts["value_a"].std() if len(pts) > 1 else 1
                    std_b = pts["value_b"].std() if len(pts) > 1 else 1
                    y_pred = mean_b + corr * (std_b / std_a) * (x_range - mean_a)
                    fig.add_trace(go.Scatter(
                        x=x_range, y=y_pred,
                        mode="lines", name="Regression",
                        line=dict(color="red", dash="dash"),
                    ))

                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No matching data for these properties")
        else:
            st.info("Select two different properties")

    # ── Tab 2: Multi-Property Comparison ──────────────────────────────────────
    with atab2:
        st.subheader("Multi-Property Comparison")
        st.caption("Compare mean values of multiple properties across sites")

        selected_props = st.multiselect(
            "Select properties to compare",
            options=sorted(prop_map.keys()),
            default=sorted(prop_map.keys())[:3] if len(prop_map) >= 3 else sorted(prop_map.keys()),
            key="multi_props",
        )
        depth_range = st.slider("Depth range (cm)", 0, 200, (0, 50), key="multi_depth")

        if selected_props:
            all_site_data = {}
            for prop_name in selected_props:
                result = api_get("/results/phys-chem", {
                    "property_id": prop_map[prop_name],
                    "depth_min": depth_range[0],
                    "depth_max": depth_range[1],
                    "page_size": PAGE_SIZE,
                })
                if result and result["items"]:
                    df = pd.DataFrame(result["items"])
                    if "site_code" in df.columns:
                        site_means = df.groupby("site_code")["value"].mean()
                        all_site_data[prop_name] = site_means.to_dict()

            if all_site_data:
                sites = sorted(set().union(*[d.keys() for d in all_site_data.values()]))
                comparison_df = pd.DataFrame(
                    {prop: [all_site_data[prop].get(s, None) for s in sites] for prop in selected_props},
                    index=sites,
                )
                comparison_df.index.name = "site_code"

                fig = go.Figure()
                colors = px.colors.qualitative.Plotly
                for i, prop in enumerate(selected_props):
                    fig.add_trace(go.Bar(
                        name=prop,
                        x=comparison_df.index,
                        y=comparison_df[prop],
                        marker_color=colors[i % len(colors)],
                    ))
                fig.update_layout(
                    barmode="group",
                    title="Mean Property Values by Site",
                    xaxis_title="Site",
                    yaxis_title="Value",
                    xaxis_tickangle=-45,
                )
                st.plotly_chart(fig, use_container_width=True)

                st.subheader("Normalized Comparison (z-scores)")
                numeric_df = comparison_df.apply(pd.to_numeric, errors="coerce")
                z_df = (numeric_df - numeric_df.mean()) / numeric_df.std()
                fig2 = go.Figure()
                for i, prop in enumerate(selected_props):
                    fig2.add_trace(go.Scatter(
                        name=prop,
                        x=z_df.index,
                        y=z_df[prop],
                        mode="lines+markers",
                        line=dict(color=colors[i % len(colors)]),
                    ))
                fig2.update_layout(
                    title="Normalized Property Trends by Site",
                    xaxis_title="Site",
                    yaxis_title="Z-Score",
                    xaxis_tickangle=-45,
                )
                st.plotly_chart(fig2, use_container_width=True)

                with st.expander("Raw comparison data"):
                    st.dataframe(comparison_df, use_container_width=True)
            else:
                st.info("No data available for selected properties")
        else:
            st.info("Select at least one property")

    # ── Tab 3: Statistical Summary ────────────────────────────────────────────
    with atab3:
        st.subheader("Statistical Summary")
        st.caption("Per-site statistics for a selected soil property")

        col1, col2 = st.columns(2)
        with col1:
            stat_prop = st.selectbox("Property", options=sorted(prop_map.keys()), key="stat_prop")
        with col2:
            depth_range = st.slider("Depth range (cm)", 0, 200, (0, 50), key="stat_depth")

        if stat_prop:
            result = api_get("/analysis/stats", {
                "property_id": prop_map[stat_prop],
                "depth_min": depth_range[0],
                "depth_max": depth_range[1],
            })

            if result and result.get("overall"):
                overall = result["overall"]
                st.subheader("Overall Statistics")
                c1, c2, c3, c4, c5 = st.columns(5)
                c1.metric("Count", overall["count"])
                c2.metric("Mean", f"{overall['mean']:.2f}")
                c3.metric("Median", f"{overall['median']:.2f}")
                c4.metric("Std Dev", f"{overall['stddev']:.2f}")
                c5.metric("Range", f"{overall['min']:.2f} – {overall['max']:.2f}")

                st.divider()

                if result["by_site"]:
                    st.subheader("Per-Site Statistics")
                    stats_df = pd.DataFrame(result["by_site"])
                    st.dataframe(stats_df, use_container_width=True, hide_index=True)

                    fig = make_subplots(rows=1, cols=2, subplot_titles=("Mean ± Std Dev by Site", "Distribution Spread"))
                    fig.add_trace(
                        go.Bar(
                            x=stats_df["site_code"],
                            y=stats_df["mean"],
                            error_y=dict(type="data", array=stats_df["stddev"], visible=True),
                            name="Mean ± StdDev",
                            marker_color="steelblue",
                        ),
                        row=1, col=1,
                    )
                    fig.add_trace(
                        go.Box(
                            x=stats_df["site_code"],
                            q1=stats_df["q1"],
                            median=stats_df["median"],
                            q3=stats_df["q3"],
                            lowerfence=stats_df["min"],
                            upperfence=stats_df["max"],
                            name="Quartiles",
                        ),
                        row=1, col=2,
                    )
                    fig.update_layout(
                        height=400,
                        showlegend=False,
                        xaxis_tickangle=-45,
                        xaxis2_tickangle=-45,
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No per-site data available")
            else:
                st.info("No data available for this selection")

    # ── Tab 4: Heatmap Map ────────────────────────────────────────────────────
    with atab4:
        st.subheader("Site Map — Colored by Property Value")
        st.caption("Sites colored by mean value of a selected property")

        col1, col2 = st.columns(2)
        with col1:
            heat_prop = st.selectbox("Property", options=sorted(prop_map.keys()), key="heat_prop")
        with col2:
            depth_range = st.slider("Depth range (cm)", 0, 200, (0, 50), key="heat_depth")

        if heat_prop:
            rows = api_get("/analysis/fertility-sites", [
                ("property_ids", prop_map[heat_prop]),
                ("depth_min", depth_range[0]),
                ("depth_max", depth_range[1]),
            ])

            if rows:
                heat_df = pd.DataFrame(rows).dropna(
                    subset=["latitude", "longitude", "mean_value"]
                )

                if not heat_df.empty:
                    v_min = heat_df["mean_value"].min()
                    v_max = heat_df["mean_value"].max()
                    v_range = v_max - v_min if v_max != v_min else 1
                    heat_df["normalized"] = (
                        (heat_df["mean_value"] - v_min) / v_range * 100
                    )
                    heat_df["color"] = heat_df["normalized"].apply(fertility_color)
                    heat_df["label"] = heat_df.apply(site_label, axis=1)
                    regions = load_ghana_regions()["features"]
                    heat_df["region"] = [
                        region_for_point(lon, lat, regions)
                        for lon, lat in zip(heat_df["longitude"], heat_df["latitude"])
                    ]
                    heat_df["popup"] = heat_df.apply(
                        lambda row: (
                            f"{row['label']}\n{row['region']}\n"
                            f"Mean: {row['mean_value']:.2f}\n"
                            f"Location: {row['latitude']:.5f}, {row['longitude']:.5f}"
                        ),
                        axis=1,
                    )
                    heat_df = heat_df[[
                        "longitude",
                        "latitude",
                        "label",
                        "region",
                        "popup",
                        "color",
                    ]]

                    st.pydeck_chart(
                        pdk.Deck(
                            map_style=LIGHT_MAP_STYLE,
                            initial_view_state=pdk.ViewState(**GHANA_CENTER),
                            layers=[
                                ghana_boundary_layer(),
                                ghana_regions_layer(),
                                pdk.Layer(
                                    "ScatterplotLayer",
                                    data=heat_df,
                                    get_position=["longitude", "latitude"],
                                    get_radius=8000,
                                    radius_min_pixels=6,
                                    radius_max_pixels=22,
                                    get_fill_color="color",
                                    get_line_color=[255, 255, 255, 230],
                                    stroked=True,
                                    line_width_min_pixels=1,
                                    pickable=True,
                                    auto_highlight=True,
                                ),
                            ],
                            tooltip={"text": "{popup}"},
                        ),
                        use_container_width=True,
                    )
                    st.caption(
                        f"Light scale: lower ({v_min:.2f}) → higher ({v_max:.2f})"
                    )
                else:
                    st.info("No sites with coordinates and matching results")
            else:
                st.info("No data available for this selection")

    # ── Tab 5: Soil Types ─────────────────────────────────────────────────────
    with atab5:
        st.subheader("Soil Type Distribution")
        st.caption("Distribution of soil classification types")

        col1, col2 = st.columns(2)
        with col1:
            classification = st.selectbox("Classification", options=["fao", "ghana"], key="soil_class")
        with col2:
            proj_id = st.number_input("Filter by project (optional)", min_value=1, step=1, key="soil_proj")

        params = {"classification": classification}
        if proj_id:
            params["project_id"] = int(proj_id)

        result = api_get("/analysis/soil-types", params)
        if result and result["items"]:
            df = pd.DataFrame(result["items"])

            tab_pie, tab_bar = st.tabs(["Pie Chart", "Bar Chart"])

            with tab_pie:
                fig = px.pie(
                    df, values="count", names="soil_type",
                    title=f"{classification.upper()} Soil Type Distribution",
                    hole=0.3,
                )
                fig.update_traces(textposition="inside", textinfo="percent+label")
                st.plotly_chart(fig, use_container_width=True)

            with tab_bar:
                fig = px.bar(
                    df, x="soil_type", y="count",
                    title=f"{classification.upper()} Soil Type Counts",
                    color="count",
                    color_continuous_scale="Blues",
                )
                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)

            with st.expander("Raw data"):
                st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No descriptive results available for this classification")


# ── Export ────────────────────────────────────────────────────────────────────
elif page == "Export":
    st.title("Data Export")

    st.subheader("Sites CSV")
    st.write("Download all sites with coordinates and project information.")
    if st.button("Download Sites CSV", key="dl_sites"):
        r = httpx.get(f"{API_BASE}/exports/sites", timeout=60)
        if r.status_code == 200:
            st.download_button(
                label="Save sites.csv",
                data=r.text,
                file_name="ghasis_sites.csv",
                mime="text/csv",
            )
        else:
            st.error(f"Export failed: {r.status_code}")

    st.divider()

    st.subheader("Sites GeoJSON")
    st.write("Download all sites as GeoJSON for GIS tools.")
    if st.button("Download GeoJSON", key="dl_geojson"):
        r = httpx.get(f"{API_BASE}/exports/geojson", timeout=60)
        if r.status_code == 200:
            st.download_button(
                label="Save sites.geojson",
                data=r.text,
                file_name="ghasis_sites.geojson",
                mime="application/geo+json",
            )
        else:
            st.error(f"Export failed: {r.status_code}")

    st.divider()

    st.subheader("Plots CSV")
    st.write("Download plots with coordinates, altitude, and specimen counts.")

    proj_id = st.number_input("Filter by project ID (optional)", min_value=1, step=1, key="exp_plots_proj")

    if st.button("Download Plots CSV", key="dl_plots"):
        params = {}
        if proj_id:
            params["project_id"] = int(proj_id)
        r = httpx.get(f"{API_BASE}/exports/plots", params=params, timeout=60)
        if r.status_code == 200:
            st.download_button(
                label="Save plots.csv",
                data=r.text,
                file_name="ghasis_plots.csv",
                mime="text/csv",
            )
        else:
            st.error(f"Export failed: {r.status_code}")

    st.divider()

    st.subheader("Specimens CSV")
    st.write("Download specimens with depth ranges and plot/site context.")

    site_id = st.number_input("Filter by site ID (optional)", min_value=1, step=1, key="exp_spec_site")

    if st.button("Download Specimens CSV", key="dl_specimens"):
        params = {}
        if site_id:
            params["site_id"] = int(site_id)
        r = httpx.get(f"{API_BASE}/exports/specimens", params=params, timeout=60)
        if r.status_code == 200:
            st.download_button(
                label="Save specimens.csv",
                data=r.text,
                file_name="ghasis_specimens.csv",
                mime="text/csv",
            )
        else:
            st.error(f"Export failed: {r.status_code}")

    st.divider()

    st.subheader("Results CSV")
    st.write("Download phys-chem results with full context.")

    props_data = api_get("/properties/phys-chem", {"page_size": PAGE_SIZE})
    properties = props_data["items"] if props_data else []
    prop_map = {p["label"]: p["property_phys_chem_id"] for p in properties}

    col1, col2 = st.columns(2)
    with col1:
        sel_prop = st.selectbox("Filter by property (optional)", options=["(all)"] + sorted(prop_map.keys()), key="exp_prop")
    with col2:
        proj_id = st.number_input("Filter by project ID (optional)", min_value=1, step=1, key="exp_proj")

    if st.button("Download Results CSV", key="dl_results"):
        params = {}
        if sel_prop != "(all)":
            params["property_id"] = prop_map[sel_prop]
        if proj_id:
            params["project_id"] = int(proj_id)
        r = httpx.get(f"{API_BASE}/exports/results", params=params, timeout=120)
        if r.status_code == 200:
            st.download_button(
                label="Save results.csv",
                data=r.text,
                file_name="ghasis_results.csv",
                mime="text/csv",
            )
        else:
            st.error(f"Export failed: {r.status_code}")
