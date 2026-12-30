# Tall Building Database of Height-Dependent Structural Characteristics

[中文说明](docs/README.zh-CN.md)

A research dataset of **600 tall-building engineering models**: 345 residential buildings
and 255 office buildings. Anonymous building identifiers
connect building properties, storeys, modal properties, input spectra, seismic
responses and material quantities.

Building- and storey-level data support the study of height-dependent structural
characteristics and probabilistic regional seismic loss assessment. The published
characteristics include modal properties, DBE elastic response profiles and material
intensities.

## Building Explorer

[**Open the Building Explorer**](https://height-dependent-building-db.edisonchenzy.chatgpt.site/web/) · [Field definitions](docs/en/data-specification.md)

Browse buildings, material inventories, DBE input spectra, modes and refined-model responses.

[![Building Explorer desktop preview](assets/building-explorer.png)](https://height-dependent-building-db.edisonchenzy.chatgpt.site/web/)

[Open preview image](assets/building-explorer.png) · [Launch the interactive explorer](https://height-dependent-building-db.edisonchenzy.chatgpt.site/web/)

## Building illustrations

![Building illustrations](assets/building-models.png)

## Interstorey drift profiles at DBE

![DBE X and Y interstorey drift profiles for the same eight refined engineering models](assets/drift-profiles.png)

The profiles show **elastic superstructure responses at the design-basis earthquake (DBE) level**
from refined finite-element models, in the X and Y directions.
Each building is linked to its input spectrum, damping ratio and modal properties.
[Response and spectrum definitions](docs/en/response-definitions.md).
Drift ratios are stored as decimals in the database and shown as percentages in figures.
[Example values and spectrum parameters](examples/data/README.md) accompany the
figure, together with a [plotting example](examples/plot_drift_profiles.py).

## Material inventories

The material inventories cover **600 buildings and 23,393 superstructure storeys**.
The anonymous `model_id` links each inventory to the building properties, illustration,
modal properties and DBE response profiles.

| Table | Record key | Records | Contents |
|---|---|---:|---|
| `materials_building` | `model_id` | 600 | Building totals, total floor area, material intensities, steel composition class and structural-steel mass fraction |
| `materials_floor` | `model_id`, `storey` | 23,393 | Floor area and concrete, reinforcement and structural steel quantities for each storey |

| Quantity | Unit | Building field | Storey field |
|---|---|---|---|
| Floor area | m² | `above_ground_area_m2` | `floor_area_m2` |
| Concrete volume | m³ | `concrete_m3` | `concrete_m3` |
| Reinforcement mass | kg | `reinforcement_kg` | `reinforcement_kg` |
| Structural steel mass | kg | `structural_steel_kg` | `structural_steel_kg` |

Storey quantities and floor areas sum to the corresponding building totals.

[Material quantity and intensity definitions](docs/en/material-quantities.md) · [Material reading example](examples/read_materials.py)

## Available data

The database provides **600 building records and PNGs**, 23,393 storeys and storey
material records, 600 building material inventories, 3,000 modal records,
600 building DBE spectrum-parameter records and 93,572 X/Y drift and floor acceleration
record positions.

| Catalog attribute | Count |
|---|---:|
| Buildings | 600 |
| Residential | 345 |
| Office | 255 |
| Building height at or below 150 m | 362 |
| Building height above 150 m | 238 |

Building height H is measured from the superstructure base to the top storey level.

## Data organization

All numerical records are stored in `data/buildings.sqlite3`. The building identifier `model_id` links building properties, modal data, DBE responses, material quantities and material intensity indicators. `storey` and `mode_role` identify storey and modal records within a building.
PNG files are stored in `data/images/` and indexed by the `images` table.

| Table | Content |
|---|---|
| models | Anonymous ID, occupancy, building height and storey count |
| building_properties | Structural system (SW, FSW, FT), mass, design intensity and acceleration, basic wind pressure |
| floors | Storey height, elevation and mass |
| modes | Modal periods, period reduction factors, four translational roles, first torsional mode, mass participation and direction |
| analysis_cases / spectra | Input spectrum, damping and earthquake demand level |
| responses | Refined-model X/Y drift and floor acceleration |
| materials_building | Building material totals, floor area, YC/YR/YS material intensities, steel composition class and structural-steel mass fraction |
| materials_floor | Storey floor area, concrete volume, reinforcement mass and structural steel mass |
| images | Anonymous static building illustrations |

Response records identify their physical quantity, units and X/Y direction. `value` is the DBE peak response for the specified building and storey. Input-spectrum parameters are defined separately.

## Read the data

The reader requires Python 3.10 or newer and has no third-party runtime dependencies.
[**Download v1.0.0 release**](https://github.com/WilsonWu-SCUT/height-dependent-building-characteristics-db/releases/tag/v1.0.0) · [SQLite (.zip)](https://github.com/WilsonWu-SCUT/height-dependent-building-characteristics-db/releases/download/v1.0.0/buildings.sqlite3.zip) · [SQLite file](data/buildings.sqlite3) · [SQL schema](templates/schema.sql)

Extract `buildings.sqlite3` from the downloaded archive. The database contains the ten data tables, a `metadata` table and three illustration views.
Run from the repository directory:

```python
from seismic_database import Database

db = Database("data/buildings.sqlite3")
print(len(db.models()))                       # 600
print(len(db.models(occupancy="office")))     # 255
print(db.read("models")[0])
```

```console
python -m seismic_database inspect data/buildings.sqlite3
python -m seismic_database validate data/buildings.sqlite3
python examples/read_drift_profiles.py
```

The `metadata` table stores the database manifest and column definitions. `data/manifest.json` provides the same manifest for browsing.
`validate data/buildings.sqlite3 --release` checks complete data coverage and consistency.

## Query with SQL

```python
import sqlite3

with sqlite3.connect("file:data/buildings.sqlite3?mode=ro", uri=True) as connection:
    rows = connection.execute(
        "SELECT storey, floor_area_m2, concrete_m3, reinforcement_kg "
        "FROM materials_floor WHERE model_id = ? ORDER BY storey",
        ("TB0578",),
    ).fetchall()
```

## Documentation

- [Scope and field definitions](docs/en/data-specification.md)
- [Seismic design conditions](docs/en/design-intensity.md)
- [Response and input-spectrum definitions](docs/en/response-definitions.md)
- [Material quantities and intensities](docs/en/material-quantities.md)
- [Data contribution guide](docs/en/publishing.md)
- [Reader example](examples/read_database.py)

Code and documentation: MIT. Published data and building illustrations:
[CC BY 4.0](DATA_LICENSE.md). Please cite the repository and the exact version used.
