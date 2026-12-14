# Corrected in this fork · Collision severity

**Status: Fixed and tested** · Post-course review · Jorge Suárez

The Agile course emphasized finding defects and testing our assumptions. This follow-up applies that process to the [original team version](https://github.com/LuisNegreteG/toronto-traffic-collision-analytics-tool/tree/0b0ef54f7a06cff2af8c65885ae5828855501553). The correction belongs to this portfolio fork.

## What went wrong

The original calculation treated a positive `FTR_COLLISIONS` flag as evidence of a fatality. An existing test even expected that result. The [Toronto Police data dictionary](https://services.arcgis.com/S9th0jAJ7bqgIRjw/arcgis/rest/services/Traffic_Collisions_Open_Data/FeatureServer/0) defines FTR as *fail to remain at the scene*. The separate `FATALITIES` field records the number of deaths.

## How to reproduce it

These five synthetic records exercise the rule from CSV input to the dashboard. They illustrate the defect and carry no estimate of Toronto’s actual fatal collision rate.

| Record | Fail to remain | Fatalities | Injury flag | Expected outcome |
| --- | --- | ---: | --- | --- |
| A | Yes | 0 | No | Property / other |
| B | Yes | 0 | Yes | Injury |
| C | Yes | 0 | No | Property / other |
| D | No | 2 | Yes | Fatal |
| E | Missing | 0 | No | Property / other |

The original pipeline dropped E and classified all four remaining records as fatal. The corrected pipeline keeps all five. **One collision out of five is fatal (20%)**. Record D counts once even though two people died.

## Acceptance criteria

- A collision is fatal only when `FATALITIES > 0`. Fatal takes precedence over injury.
- Changing the FTR flag leaves the severity classification unchanged. A missing FTR value alone cannot remove a record.
- The overview chart, filter and metric cards use the same severity classification.

## Verification

Three regression checks failed against the original logic. After the correction, **50 tests passed** with Python 3.12, including the nine pedestrian analysis tests. I also updated the synthetic inputs and dashboard tests to match the current data fields and run without a local copy of the full city dataset.

```bash
python -m pytest -q tests -k 'fail_to_remain or recorded_fatalities'
python -m pytest -q
```

[Severity tests](../tests/test_severity_analysis.py) · [Dashboard tests](../tests/test_dashboard_components.py) · [Review the code changes](https://github.com/jorgesuarezbuenrostro/toronto-traffic-collision-analytics-tool/compare/0b0ef54f7a06cff2af8c65885ae5828855501553...2138577725f3ed62ec45ac94f7e47ca2e3cb9008)

[Back to the project](../README.md)
