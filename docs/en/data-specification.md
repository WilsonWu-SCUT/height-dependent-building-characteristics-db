# Scope and field definitions

[中文](../zh/data-specification.md) · [Response definitions](response-definitions.md) · [Material quantities and intensities](material-quantities.md)

The dataset contains 600 tall buildings, with building and storey properties, modal data, DBE elastic responses, and material quantities and intensities. Table names below refer to tables in [buildings.sqlite3](../../data/buildings.sqlite3).

## Shared identifiers

| Database column | Unit | Description |
|---|---|---|
| `model_id` | — | Anonymous building identifier, shared across tables |
| `storey` | — | Superstructure storey number, starting at 1 |

`model_id` links a building's properties, modal data, DBE responses, material quantities and material intensity indicators.
Together with `storey`, it links the properties, responses and material quantities of the same storey.
Use `mode_role` to select a modal category within the building.

## `models` — Building catalog

| Database column | Unit | Description |
|---|---|---|
| `occupancy` | — | Building use: residential or office |
| `building_height_m` | m | Building height H, from the superstructure base to the top storey level |
| `storeys` | — | Number of superstructure storeys |

## `building_properties` — Building properties

| Database column | Unit | Description |
|---|---|---|
| `structure_system` | — | Shear wall (SW), frame–shear wall (FSW), or framed tube (FT) |
| `total_mass_t` | t | Total building model mass |
| `fortification_intensity` | — | Seismic design intensity: 6, 7 or 8 |
| `design_acceleration_g` | g | DBE ground acceleration, expressed in units of gravitational acceleration g |
| `basic_wind_pressure_kpa` | kPa | Basic wind pressure |

## `floors` — Storey properties

| Database column | Unit | Description |
|---|---|---|
| `storey_height_m` | m | Storey height: difference between consecutive storey elevations |
| `elevation_m` | m | Storey elevation relative to the superstructure base |
| `mass_t` | t | Storey mass |

## `modes` — Modal data

Each row of `modes` describes one modal category of one building. The database columns are grouped below by their purpose.

### Record information

Use the building identifier `model_id` together with the modal category `mode_role` to select a row.
For example, `model_id=TB0578` and `mode_role=translation_1` select the longer-period first-order translational mode of building TB0578.

| Database column | Description |
|---|---|
| `model_id` | Anonymous building identifier, such as TB0578 |
| `mode_role` | Modal category; the available values are listed below |
| `mode_index` | Sequence number of the mode in the building model |

| Value of `mode_role` | Modal category |
|---|---|
| `translation_1` | First-order translation with the longer period |
| `translation_2` | First-order translation with the shorter period |
| `translation_1_second` | Second-order translation paired with the longer-period first-order mode |
| `translation_2_second` | Second-order translation paired with the shorter-period first-order mode |
| `torsion_1` | First torsional mode |

### Structural modal properties

| Database column | Unit | Description |
|---|---|---|
| `period_s` | s | Structural natural period before period reduction |
| `mass_participation_x` | ratio | Effective modal mass fraction in X, stored from 0 to 1 |
| `mass_participation_y` | ratio | Effective modal mass fraction in Y, stored from 0 to 1 |
| `direction_angle_deg` | ° | Modal direction angle measured from the X axis |

### Period reduction parameters

| Database column | Unit | Purpose |
|---|---|---|
| `period_reduction_factor` | ratio | Determines the reference reduced modal period; greater than 0 and less than 1 |
| `reference_spectrum_period_s` | s | Reference reduced modal period |
| `response_period_reduction_factor` | ratio | Determines the modal period used for the DBE response-spectrum calculation; greater than 0 and at most 1 |
| `response_spectrum_period_s` | s | Modal period used for the DBE response-spectrum calculation |

A response calculation period reduction factor of 1 uses the unreduced structural natural period.

Period reduction and Python reading examples are explained in [response definitions](response-definitions.md).

## `analysis_cases` — Building DBE spectrum parameters

| Parameter | Database column | Unit | Description |
|---|---|---|---|
| Earthquake level | `level` | — | `design_basis` denotes DBE |
| Spectrum family | `spectrum_family` | — | `GB50011` or `Guangdong` |
| Damping ratio | `damping_ratio` | ratio | Stored as a fraction; 0.05 means 5% |
| Maximum seismic influence coefficient | `alpha_max` | ratio | Maximum seismic influence coefficient of the input spectrum |
| Characteristic period | `characteristic_period_s` | s | Characteristic period of the input spectrum |

## `spectra` — Input response-spectrum points

| Database column | Unit | Description |
|---|---|---|
| `period_s` | s | Period T at an input response-spectrum sample point |
| `sa_m_s2` | m/s² | Spectral acceleration Sa at the sample period |
| `damping_ratio` | ratio | Damping ratio of the input response spectrum |

## `responses` — Storey responses

| Database column | Unit | Description |
|---|---|---|
| `direction` | — | Response direction: X or Y |
| `quantity` | — | Response quantity: idr for interstorey drift ratio, acceleration for floor acceleration |
| `acceleration_kind` | — | Type identifier accompanying acceleration records; NULL for drift records |
| `unit` | — | Unit of value: ratio for drift, m/s2 for acceleration |
| `value` | as stated in unit | Peak response for the specified building, storey and X or Y direction |

## Material quantities and intensities

The two material tables describe the same buildings and are linked by `model_id`. Together they provide building material intensity indicators and the storey quantities used to describe their distribution with height.

### `materials_building` — Building quantities and intensity indicators

| Database column | Unit | Description |
|---|---|---|
| `concrete_m3` | m³ | Building concrete volume |
| `reinforcement_kg` | kg | Building reinforcement mass |
| `structural_steel_kg` | kg | Building structural steel mass |
| `above_ground_area_m2` | m² | Total superstructure floor area used for material intensities; sum of storey floor_area_m2 |
| `steel_composition_class` | — | Building category based on structural_steel_fraction: low for <0.1, intermediate for 0.1–<0.5, high for ≥0.5; determines the YR and YS definitions below |
| `yc_m3_m2` | m³/m² | YC: concrete volume per unit floor area |
| `yr_kg_m3` | kg/m³ | YR: reinforcement intensity per unit concrete volume, using the steel composition class convention below |
| `ys_kg_m2` | kg/m² | YS: structural steel intensity per unit floor area, using the steel composition class convention below |
| `structural_steel_fraction` | ratio | Structural steel mass divided by reinforcement plus structural steel mass |

### `materials_floor` — Storey quantities and floor area

| Database column | Unit | Description |
|---|---|---|
| `floor_area_m2` | m² | Storey floor area |
| `concrete_m3` | m³ | Storey concrete volume |
| `reinforcement_kg` | kg | Storey reinforcement mass |
| `structural_steel_kg` | kg | Storey structural steel mass |

### Material intensity definitions

The YC, YR and YS indicators use the following definitions.

| Indicator | Steel composition class | Building-level definition |
|---|---|---|
| YC | All | `concrete_m3 / above_ground_area_m2` |
| YR | `low` | `(reinforcement_kg + structural_steel_kg) / concrete_m3` |
| YR | `intermediate`, `high` | `reinforcement_kg / concrete_m3` |
| YS | `low` | 0 |
| YS | `intermediate`, `high` | `structural_steel_kg / above_ground_area_m2` |

Building indicators are stored in `materials_building`.
See [material quantities and intensities](material-quantities.md) for the linked data and reading example.

## `images` — Building illustrations

| Database column | Unit | Description |
|---|---|---|
| `relative_path` | — | PNG file path relative to the data directory |

## SQLite metadata and illustration views

The `metadata` table has two columns: `key` identifies the record (`manifest` or `schema`),
and `value` stores the corresponding JSON object as text.
`illustration_cases` and `illustration_modes` select records for the eight illustrated buildings.
`illustration_profiles` joins their drift responses and storey elevations; its `idr` column is
`responses.value` for `quantity=idr`. Other view columns use the definitions above.

## Units and missing values

`ratio` denotes a dimensionless decimal. Interstorey drift ratios are stored as decimals in the database and shown as percentages in figures.
Mass participation and damping ratios are also stored as fractions from 0 to 1.
SQL NULL values indicate missing data; zero is a known numerical zero.
Storey material quantities and floor areas sum to their building totals.
Column definitions are specified in [schema.json](../../seismic_database/schema.json); the SQL schema is provided in [schema.sql](../../templates/schema.sql).
