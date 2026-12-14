"""Geography page."""
import streamlit as st

import charts
import components as UI
import config as C
import design as D


@st.fragment
def _render_category_heatmap(df) -> None:
    """Isolated fragment: changing Crime Category updates ONLY this map."""
    cats = df[C.COL_CATEGORY].value_counts().index.tolist()
    with st.container(border=True):
        st.markdown('<div class="card-title">District Heat Map — By Crime Category</div>', unsafe_allow_html=True)
        sel_cat = st.selectbox(
            "Select Crime Category",
            cats,
            index=0,
            key="geo_dist_map_cat_sel",
            label_visibility="collapsed",
        )
        cat_cnt = int((df.loc[df[C.COL_DISTRICT_STATUS] == "Assigned", C.COL_CATEGORY] == sel_cat).sum())
        st.markdown(
            f'<div class="card-sub">Showing <b>{cat_cnt:,}</b> assigned news reports for <b>{sel_cat}</b></div>',
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            charts.district_heatmap(df, category=sel_cat, height=542),
            key="geo_dist_map_cat",
            width="stretch",
            config={"displayModeBar": False},
        )


@st.fragment
def _render_district_breakdown(assigned_df) -> None:
    """Isolated fragment: changing District updates ONLY this breakdown card."""
    dist_list = assigned_df[C.COL_DISTRICT].value_counts().index.tolist()
    with st.container(border=True):
        h_left, h_right = st.columns([2, 1], gap="medium")
        with h_left:
            st.markdown('<div class="card-title">District Crime Breakdown</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="card-sub">Select any district to inspect its crime categories, volume, and casualties</div>',
                unsafe_allow_html=True,
            )
        with h_right:
            sel_dist = st.selectbox(
                "Select District",
                dist_list,
                index=0,
                key="geo_selected_district",
                label_visibility="collapsed",
            )

        dsub = assigned_df[assigned_df[C.COL_DISTRICT] == sel_dist]
        d_total = len(dsub)
        d_fatal = int(dsub["Fatal"].sum())
        d_deaths = int(dsub["Deaths_Exact"].sum())
        d_injured = int(dsub["Injured_Exact"].sum())
        d_top_cat = dsub[C.COL_CATEGORY].value_counts().index[0] if not dsub.empty else "N/A"

        UI.kpi_row([
            (f"{sel_dist} News", f"{d_total:,}", f"{d_total / len(assigned_df) * 100:.2f}% of assigned news"),
            ("Top Crime Category", d_top_cat, f"{int((dsub[C.COL_CATEGORY] == d_top_cat).sum()):,} reports"),
            ("Fatal Reports", f"{d_fatal:,}", f"{d_fatal / d_total * 100:.1f}% lethality" if d_total else "0%"),
            ("Reported Deaths", f"{d_deaths:,}", "Exact reported count"),
            ("Reported Injured", f"{d_injured:,}", "Exact reported count"),
        ])
        UI.spacer(6)
        st.plotly_chart(
            charts.category_bar(dsub, n=15, height=400),
            key="geo_dist_cat_breakdown",
            width="stretch",
            config={"displayModeBar": False},
        )


def render(df) -> None:
    UI.page_header("Geography", "Where the news comes from: districts, cities, categories and language coverage")
    if df.empty:
        UI.empty_state()
        return

    # ── District Assignment & Flagging Overview ──
    if C.COL_DISTRICT in df.columns and C.COL_DISTRICT_STATUS in df.columns:
        total = len(df)
        status_counts = df[C.COL_DISTRICT_STATUS].value_counts()
        assigned = int(status_counts.get("Assigned", 0))
        not_spec = int(status_counts.get("Not Specified", 0))
        prov_only = int(status_counts.get("Province / Region Only", 0))
        outside = int(status_counts.get("Outside Pakistan", 0))
        unclear = int(status_counts.get("Unclear / Multi-Location", 0))
        n_districts = int(df.loc[df[C.COL_DISTRICT_STATUS] == "Assigned", C.COL_DISTRICT].nunique())

        UI.kpi_row([
            ("Assigned to District", f"{assigned:,}", f"{assigned / total * 100:.1f}% across {n_districts} districts"),
            ("Not Specified", f"{not_spec:,}", f"{not_spec / total * 100:.1f}% (flagged)"),
            ("Province / Region Only", f"{prov_only:,}", f"{prov_only / total * 100:.1f}% (flagged)"),
            ("Outside Pakistan", f"{outside:,}", f"{outside / total * 100:.1f}% (flagged)"),
            ("Unclear / Multi-Location", f"{unclear:,}", f"{unclear / total * 100:.1f}% (flagged)"),
        ])
        UI.spacer(8)

        with st.expander("View Flagged / Unassigned Locations Breakdown", expanded=False):
            flagged = df[df[C.COL_DISTRICT_STATUS] != "Assigned"]
            if flagged.empty:
                st.info("All filtered records are assigned to a district.")
            else:
                flag_tbl = (
                    flagged.groupby([C.COL_DISTRICT_STATUS, C.COL_CITY], dropna=False)
                    .size()
                    .reset_index(name="News Count")
                    .sort_values("News Count", ascending=False)
                    .rename(columns={C.COL_DISTRICT_STATUS: "Flag Reason", C.COL_CITY: "Location (City)"})
                )
                st.dataframe(flag_tbl, hide_index=True, width="stretch", height=260)
        UI.spacer(8)

        # ── District Heat Maps: (1) All Crime News, (2) By Crime Category ──
        map_left, map_right = st.columns(D.RATIO_1_1, gap=D.GAP)
        with map_left:
            UI.chart_card(
                "District Heat Map — All Crime News",
                charts.district_heatmap(df, category=None, height=600),
                "geo_dist_map_all",
                "Total crime news coverage across Pakistan districts (log-scaled color for visibility)",
            )
        with map_right:
            _render_category_heatmap(df)
        UI.spacer(8)

        # ── Per Capita News Coverage (2023 Census) ──
        pc_left, pc_right = st.columns(D.RATIO_1_1, gap=D.GAP)
        with pc_left:
            UI.chart_card(
                "Per Capita News Coverage Heat Map (per 100,000 Pop.)",
                charts.district_per_capita_heatmap(df, height=600),
                "geo_dist_per_capita_map",
                "News reports per 100,000 population (PBS 2023 Census). Note: reflects media news coverage, not actual crime rates.",
            )
        with pc_right:
            UI.chart_card(
                "Top 15 Districts — News Coverage per 100,000 Pop.",
                charts.district_per_capita_bar(df, n=15, height=600),
                "geo_dist_per_capita_bar",
                "Districts with highest news coverage relative to 2023 Census population (media coverage only, not actual crime rates).",
            )
        UI.spacer(8)

        # ── District-Specific Crime Breakdown (with District Filter on top) ──
        assigned_df = df[df[C.COL_DISTRICT_STATUS] == "Assigned"]
        if not assigned_df.empty:
            _render_district_breakdown(assigned_df)
        UI.spacer(8)

    # ── Row 1: Top Cities (%) + City by Category Heatmap ──
    left, right = st.columns(D.RATIO_1_1, gap=D.GAP)
    with left:
        UI.chart_card("Top 15 Cities", charts.city_bar(df), "geo_cities",
                      "Share of total news coverage per city")
    with right:
        UI.chart_card("City by Category", charts.city_category_heatmap(df), "geo_heat",
                      "Top 12 cities and top 10 categories")

    # ── Row 2: City Lethality Rate + Casualty Severity ──
    left, right = st.columns(D.RATIO_1_1, gap=D.GAP)
    with left:
        UI.chart_card("City Lethality Rate", charts.city_lethality_rate(df), "geo_lethality",
                      "Percentage of news with at least 1 death — cities with 80+ news only")
    with right:
        UI.chart_card("Casualty Severity Index", charts.city_casualty_severity(df), "geo_severity",
                      "Deaths and injuries per 100 news — cities with 80+ news only")

    # ── Row 3: Monthly Trend + Language Mix ──
    left, right = st.columns(D.RATIO_1_1, gap=D.GAP)
    with left:
        UI.chart_card("Top 5 Cities: Monthly Trend", charts.city_trend(df), "geo_trend")
    with right:
        UI.chart_card("Language Mix by City", charts.city_language_mix(df), "geo_lang",
                      "Share of Urdu and English news in the top 10 cities")

    # ── Row 4: Fatal News by City ──
    left, right = st.columns(D.RATIO_2_1, gap=D.GAP)
    with left:
        UI.chart_card("Fatal News by City", charts.city_fatal_bar(df), "geo_fatal",
                      "Top 10 cities as share of all fatal news")
