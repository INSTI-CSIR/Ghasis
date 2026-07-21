import httpx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import pydeck as pdk
import streamlit as st

API_BASE = st.sidebar.text_input("API URL", value="http://localhost:8000", key="api_base")

st.sidebar.divider()
page = st.sidebar.radio(
    "Navigate",
    ["Overview", "Explorer", "Soil Analysis", "Export"],
    index=0,
)


def api_get(path: str, params: dict | None = None):
    try:
        r = httpx.get(f"{API_BASE}{path}", params=params, timeout=30)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"API error: {e}")
        return None


# ── Overview ──────────────────────────────────────────────────────────────────
if page == "Overview":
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

    sites_data = api_get("/sites", {"page_size": 1000})
    if sites_data and sites_data["items"]:
        df = pd.DataFrame(sites_data["items"])
        df = df.dropna(subset=["latitude", "longitude"])

        midpoint = [df["latitude"].mean(), df["longitude"].mean()]

        st.pydeck_chart(
            pdk.Deck(
                initial_view_state=pdk.ViewState(
                    latitude=midpoint[0],
                    longitude=midpoint[1],
                    zoom=8,
                ),
                layers=[
                    pdk.Layer(
                        "ScatterplotLayer",
                        data=df,
                        get_position=["longitude", "latitude"],
                        get_radius=200,
                        get_fill_color=[30, 144, 255, 180],
                        pickable=True,
                        auto_highlight=True,
                    ),
                ],
                tooltip={"text": "{site_code}"},
            ),
            use_container_width=True,
        )
        st.caption(f"Showing {len(df)} of {sites_data['total']} sites")
    else:
        st.info("No sites to display")


# ── Explorer ──────────────────────────────────────────────────────────────────
elif page == "Explorer":
    st.title("Data Explorer")

    tab1, tab2, tab3 = st.tabs(["Projects", "Sites", "Specimens"])

    with tab1:
        st.subheader("Projects")
        search = st.text_input("Search projects", key="proj_search")
        params = {"page_size": 200}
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
        params = {"page_size": 100}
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
        st.subheader("Specimens")
        search = st.text_input("Search specimen codes", key="spec_search")
        plot_id = st.number_input("Filter by plot ID", min_value=1, step=1, key="spec_plot_filter")
        params = {"page_size": 100}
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

    props_data = api_get("/properties/phys-chem", {"page_size": 200})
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
            "page_size": 1000,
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

    st.subheader("Results CSV")
    st.write("Download phys-chem results with full context.")

    props_data = api_get("/properties/phys-chem", {"page_size": 200})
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
