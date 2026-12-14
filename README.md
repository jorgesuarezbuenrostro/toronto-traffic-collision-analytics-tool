# Toronto Traffic Collision Analytics

**Agile Software Development · Master of Data Analytics · University of Niagara Falls Canada**

Where and when are collisions most often reported in Toronto? How often do they involve pedestrians?

Our four-person team built a **Streamlit dashboard** so users could compare neighbourhoods, explore hourly patterns and filter collision records by year and severity. We planned the work in **Taiga** and delivered it over **two Scrum sprints**.

## My contribution

I took two user stories from acceptance criteria to working Python code. The team merged both pull requests.

| Sprint | What I built | Evidence |
| --- | --- | --- |
| 1 · Location data | I cleaned missing and placeholder neighbourhood values, flagged missing or zero coordinates and added checks to compare the cleaned records with the original data. | [US5](https://github.com/LuisNegreteG/toronto-traffic-collision-analytics-tool/issues/5) · [PR #26](https://github.com/LuisNegreteG/toronto-traffic-collision-analytics-tool/pull/26) |
| 2 · Pedestrian involvement | I wrote tests and built a summary that counts collisions with and without pedestrians. The function can report unknown values separately. | [US10](https://github.com/LuisNegreteG/toronto-traffic-collision-analytics-tool/issues/10) · [PR #29](https://github.com/LuisNegreteG/toronto-traffic-collision-analytics-tool/pull/29) |

[Location cleaning](src/cleaning/clean_analytical.py) · [Pedestrian analysis](src/pedestrian_analysis.py) · [Automated tests](tests/test_pedestrian_analysis.py)

## What the dashboard shows

![The Streamlit dashboard ranks Toronto neighbourhoods by reported collision count and shows their cumulative share.](docs/neighbourhood-dashboard.png)

*From our class demonstration. The chart shows where reports concentrate. Comparing risk across neighbourhoods would also require data on traffic volumes.*

## How we worked in Agile

We prioritized **16 user stories** in Taiga. The first sprint established the data pipeline and dashboard structure. In the second, we added filters and analytical views, integrated the components and refactored shared code. We used GitHub issues to connect each of my Taiga stories to its acceptance criteria and pull request.

<details>
<summary>View the team's Taiga backlog</summary>

![Taiga backlog with the 16 user stories, priorities and story points, including US5 and US10.](docs/taiga-backlog.png)

</details>

## Data quality review · Corrected in this fork

In a review after the course, I found that the original severity calculation treated a failure to remain at the scene (`FTR_COLLISIONS`) as evidence of a fatality. This fork counts a collision as fatal only when **`FATALITIES > 0`**. The dashboard and the underlying analysis now use the same rule.

[See the failing example, correction and regression tests](docs/README.md) · [Toronto Police data definitions](https://services.arcgis.com/S9th0jAJ7bqgIRjw/arcgis/rest/services/Traffic_Collisions_Open_Data/FeatureServer/0)

## Run locally

With Python 3.12 in a virtual environment, install the dependencies and run the tests. The tests use small fixtures and run without the city CSV.

```bash
git clone https://github.com/jorgesuarezbuenrostro/toronto-traffic-collision-analytics-tool.git
cd toronto-traffic-collision-analytics-tool
python -m pip install -r requirements.txt
python -m pytest -q
```

To run the dashboard, download the [Toronto Police traffic collisions data](https://data.torontopolice.on.ca/datasets/bc4c72a793014a55a674984ef175a6f3_0/explore) as a CSV. Save it as `data/Traffic_Collisions_Open_Data.csv` in the project root, then run the following command and select **Load Collision Data** in the sidebar.

```bash
python -m streamlit run dashboard.py
```

## Project credits

**Bruno Sassi · Jorge Suárez · Luis Negrete · Tiago Ceolato**

This is my portfolio fork of our [team repository](https://github.com/LuisNegreteG/toronto-traffic-collision-analytics-tool). The [original class version](https://github.com/LuisNegreteG/toronto-traffic-collision-analytics-tool/tree/0b0ef54f7a06cff2af8c65885ae5828855501553) preserves our submission before the follow-up review.
