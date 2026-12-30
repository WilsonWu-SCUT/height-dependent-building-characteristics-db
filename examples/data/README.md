# Building and drift illustrations

The eight illustrated buildings have heights between 100 and 200 m and belong to
the 600-building database in `data/buildings.sqlite3`. Their ordered identifiers
are listed in [illustrations.json](illustrations.json).

| Model | Occupancy | Building height (m) | Storeys |
|---|---|---:|---:|
| TB0103 | residential | 101.5 | 32 |
| TB0162 | residential | 124.4 | 43 |
| TB0272 | residential | 149.75 | 46 |
| TB0361 | residential | 171.5 | 48 |
| TB0129 | office | 105.9 | 29 |
| TB0245 | office | 147.4 | 38 |
| TB0578 | office | 167.7 | 39 |
| TB0400 | office | 194.04 | 39 |

The same SQLite database provides three illustration views:

| View | Records | Content |
|---|---:|---|
| `illustration_profiles` | 628 | Building identifiers, X/Y storey drift values and elevations |
| `illustration_cases` | 8 | Input-spectrum identifiers, DBE level, damping and spectrum parameters |
| `illustration_modes` | 8 | The first principal translational mode (T1) for each building |

`model_id` is the anonymous building identifier and links the illustration views.
`mode_role=translation_1` denotes the first principal translational mode (T1).
The `idr` column in `illustration_profiles` stores the dimensionless drift ratio; figures display `idr * 100` in percent.
The `elevation_m` column gives elevation above the superstructure base in metres.
The full `responses`, `analysis_cases`, `modes` and `spectra` tables are available in the same database.
See [field definitions](../../docs/en/data-specification.md) and [response definitions](../../docs/en/response-definitions.md).

Read the views or reproduce the figures from the repository root:

```console
python -m examples.read_drift_profiles
python -m examples.plot_drift_profiles
python -m examples.plot_building_models
```

Reading uses only the Python standard library. Plotting additionally requires Matplotlib.
Building PNGs are stored in `data/images/`. Data and images: CC BY 4.0.
