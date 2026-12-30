# Material quantities and intensities

[中文](../zh/material-quantities.md) · [Field definitions](data-specification.md)

The material data cover 600 buildings and 23,393 superstructure storeys. The same `model_id` links the material quantities and intensity indicators to building height, structural properties, modal data and DBE responses.

## Building and storey data

| Table | Records | Content |
|---|---:|---|
| `materials_building` | 600 | Building quantities, total floor area, YC/YR/YS material intensities and material classification |
| `materials_floor` | 23,393 | Storey floor area and material quantities, linked to storey properties and responses by `model_id` and `storey` |

| Quantity | Unit | Building column | Storey column |
|---|---|---|---|
| Floor area | m² | `above_ground_area_m2` | `floor_area_m2` |
| Concrete volume | m³ | `concrete_m3` | `concrete_m3` |
| Reinforcement mass | kg | `reinforcement_kg` | `reinforcement_kg` |
| Structural steel mass | kg | `structural_steel_kg` | `structural_steel_kg` |

Storey quantities and floor areas sum to the corresponding building totals.

## Material intensity indicators

| Indicator | Building column | Unit | Definition |
|---|---|---|---|
| YC | `yc_m3_m2` | m³/m² | Concrete volume per unit floor area |
| YR | `yr_kg_m3` | kg/m³ | Reinforcement intensity per unit concrete volume, according to the steel composition class |
| YS | `ys_kg_m2` | kg/m² | Structural steel intensity per unit floor area, according to the steel composition class |

For `steel_composition_class=low`, YR uses the combined reinforcement and structural steel mass, and YS is zero. For `intermediate` and `high`, YR uses reinforcement mass and YS uses structural steel mass. The equations are listed in the [material intensity definitions](data-specification.md#material-intensity-definitions).

Building indicators are stored in `materials_building`.

## Steel composition classes

`steel_composition_class` classifies buildings by `structural_steel_fraction` and determines the definitions of YR and YS: `low` is below 10%, `intermediate` is 10% to below 50%, and `high` is at least 50%. `structural_steel_fraction` is structural steel mass divided by the combined reinforcement and structural steel mass.

| Occupancy | Low steel composition | Intermediate steel composition | High steel composition |
|---|---:|---:|---:|
| Residential | 345 | 0 | 0 |
| Office | 137 | 98 | 20 |

## Read linked building, material and response data

```python
from seismic_database import Database

db = Database("data/buildings.sqlite3")
model_id = "TB0578"
building = next(r for r in db.models() if r["model_id"] == model_id)
materials = next(r for r in db.read("materials_building") if r["model_id"] == model_id)
storey_materials = [r for r in db.read("materials_floor") if r["model_id"] == model_id]
drift_x = db.responses(model_id, quantity="idr", direction="X")

print(building["building_height_m"], materials["yc_m3_m2"])
print(len(storey_materials), len(drift_x))
```
