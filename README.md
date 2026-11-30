# New York City Collisions: An Interactive Data Story

An interactive exploration of reported motor vehicle collisions in New York City from 2017 through 2025. The application compares the total number of reported collisions with the percentage involving at least one injured person.

The **Story** tab introduces the central comparison. **Explore It Yourself** allows readers to filter the reported results by year and borough and examine annual patterns, weekday/hour comparisons, and pedestrian/cyclist injury crash concentrations.

## Data

Source: [NYPD Motor Vehicle Collisions—Crashes](https://data.cityofnewyork.us/d/h9gi-nx95), NYC Open Data.

The application reads three aggregated CSV files in `outputs/tables/`, prepared from 1,274,912 selected-period collision records. It does not download the full source dataset on each page load.

- `app_annual_borough.csv`: annual collision and injury counts grouped by borough.
- `app_hourly_borough.csv`: collision and injury counts by year, borough, weekday, and hour.
- `app_map_by_year_borough.csv`: coordinate-grid pedestrian and cyclist injury crash counts.

The injury-involving share divides the number of crashes with one or more recorded injuries by crashes with a valid overall injury count. Missing borough information is retained in citywide summaries. The map excludes crashes without valid coordinates. None of the visualizations estimate per-traveler risk because traffic exposure is not included.

## Run locally

```powershell
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

## Deployment

Deploy `app.py` from the repository's `main` branch on [Streamlit Community Cloud](https://share.streamlit.io/). Keep the three CSV files under `outputs/tables/`, as shown in the repository. The deployment entrypoint is `app.py`.
