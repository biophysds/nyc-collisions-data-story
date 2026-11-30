except (FileNotFoundError, ValueError) as error:
    st.error(str(error))
    st.stop()

min_year, max_year = int(annual["year"].min()), int(annual["year"].max())
with st.sidebar:
    st.header("Explore the data")
    year_lo, year_hi = st.slider("Year range", min_year, max_year, (min_year, max_year))
    borough_scope = st.radio(
        "Geographic coverage",
        ["All records (including unknown borough)", "Five known boroughs", "Select boroughs", "Unknown borough only"],
        help="A missing borough label is not one of the five boroughs. Choose whether those records belong in the analysis.",
    )
    selected_boroughs = (
        st.multiselect("Boroughs", BOROUGHS, default=[])
        if borough_scope == "Select boroughs" else []
    )
    heatmap_metric = st.selectbox("Heatmap measure", ["Average crashes per weekday/hour",
                                                       "Injury-involving percentage"])
    road_user = st.radio("Map injury category", ["Pedestrian and cyclist", "Pedestrian", "Cyclist"])
    st.caption("All records includes collisions with missing borough information. "
               "Five known boroughs excludes those records. An empty specific-borough selection shows no results.")

story_tab, explore_tab = st.tabs(["The Story", "Explore It Yourself"])

with story_tab:
    story = aggregate(annual, ["year"]).sort_values("year")
    peak_crash = story.loc[story["crashes"].idxmax()]
    valid_rates = story.dropna(subset=["injury_pct"])
    peak_injury = valid_rates.loc[valid_rates["injury_pct"].idxmax()] if not valid_rates.empty else None
    if peak_injury is None:
        headline = f"{int(peak_crash['year'])} had the greatest number of reported crashes"
    elif int(peak_crash["year"]) == int(peak_injury["year"]):
        headline = f"{int(peak_crash['year'])} led both crash counts and injury involvement"
    else:
        headline = (f"The busiest reported crash year was {int(peak_crash['year'])}; "
                    f"the highest injury share was in {int(peak_injury['year'])}")
    st.subheader(headline)
    overall_crashes = int(story["crashes"].sum())
    overall_valid = int(story["valid_injury"].sum())
    overall_injury = int(story["injury_crashes"].sum())
    a, b = st.columns(2)
    a.metric("Reported crashes", f"{overall_crashes:,}")
    b.metric("Crashes involving injury", f"{100*overall_injury/overall_valid:.1f}%" if overall_valid else "N/A")
    story_chart, _ = yearly_fig(annual)
    st.plotly_chart(story_chart, use_container_width=True, key="story_annual_chart")
    st.write("One measure counts reported collisions; the other counts the percentage with at least one injury. "
             "The measures answer different questions and should not be used as substitutes for each other.")
    st.caption("This is a descriptive study. The records lack traffic exposure, so the charts do not measure risk per traveler.")

with explore_tab:
    year_mask = annual["year"].between(year_lo, year_hi)
    filtered_annual = annual.loc[year_mask].copy()
    filtered_hourly = hourly.loc[hourly["year"].between(year_lo, year_hi)].copy()
    filtered_map = mapped.loc[mapped["year"].between(year_lo, year_hi)].copy()
    if borough_scope == "Select boroughs" and not selected_boroughs:
        st.info("No boroughs selected. Choose at least one borough to show results.")
        st.stop()

    if borough_scope == "Five known boroughs":
        allowed = BOROUGHS
    elif borough_scope == "Select boroughs":
        allowed = selected_boroughs
    elif borough_scope == "Unknown borough only":
        allowed = ["UNKNOWN"]
    else:
        allowed = None

    if allowed is not None:
        filtered_annual = filtered_annual[filtered_annual["borough"].isin(allowed)]
        filtered_hourly = filtered_hourly[filtered_hourly["borough"].isin(allowed)]
        filtered_map = filtered_map[filtered_map["borough"].isin(allowed)]

    if filtered_annual.empty:
        st.warning("No collisions match this selection. Choose another borough or year range.")
    else:
        crashes = int(filtered_annual["crashes"].sum())
        valid = int(filtered_annual["valid_injury"].sum())
        injured_crashes = int(filtered_annual["injury_crashes"].sum())
        if borough_scope == "All records (including unknown borough)":
            label = "all NYPD collision records (including unknown boroughs)"
        elif borough_scope == "Five known boroughs":
            label = "the five boroughs with known borough labels"
        elif borough_scope == "Unknown borough only":
            label = "crashes without a recorded borough"
        else:
            label = ", ".join(x.title() for x in selected_boroughs)
        rate_text = f"{100 * injured_crashes / valid:.1f}%" if valid else "unavailable"
        st.write(f"For {label}, from {year_lo} through {year_hi}, there were **{crashes:,} reported crashes**. "
                 f"**{rate_text}** involved an injury among **{valid:,} records with a valid overall injury count**.")
        a, b, c = st.columns(3)
        a.metric("Reported crashes", f"{crashes:,}")
        b.metric("Injury-involving crashes", f"{injured_crashes:,}")
        c.metric("Injury-involving share", rate_text)
        st.subheader("Annual comparisons")
        chart, years = yearly_fig(filtered_annual)
        st.plotly_chart(chart, use_container_width=True, key="explore_annual_chart")
        st.subheader("Borough comparisons")
        chart, boroughs = borough_fig(filtered_annual)
        if chart is None:
            st.info("This selection has no collisions assigned to a recognized borough.")
        else:
            st.plotly_chart(chart, use_container_width=True, key="explore_borough_chart")
        st.subheader("Weekday and hour")
        if filtered_hourly.empty:
            st.info("There are no valid crash times in this selection.")
        else:
            st.plotly_chart(hourly_fig(filtered_hourly, (year_lo, year_hi), heatmap_metric),
                            use_container_width=True, key="explore_hourly_chart")
        st.subheader("Pedestrian and cyclist injury concentrations")
        chart = geo_fig(filtered_map, road_user) if not filtered_map.empty else None
        if chart is None:
            st.info("There are no mapped injury-related collisions matching this selection.")
        else:
            st.plotly_chart(chart, use_container_width=True, key="explore_map_chart")
        st.caption("Map cells approximate 0.01-degree coordinate bins. Mapped counts omit records without usable coordinates; "
                   "road-user categories may overlap in the same crash.")
        st.download_button("Download selected annual totals (CSV)",
                           years.to_csv(index=False).encode("utf-8"),
                           file_name="selected_annual_collisions.csv", mime="text/csv")

st.caption(f"Source: NYPD Motor Vehicle Collisions—Crashes, NYC Open Data ({SOURCE}). "
           "Prepared from the saved 2017–2025 study extract.")
