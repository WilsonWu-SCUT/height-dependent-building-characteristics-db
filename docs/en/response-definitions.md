# DBE elastic responses and input response spectra

[中文](../zh/response-definitions.md) · [Field definitions](data-specification.md)

## Response data

The dataset provides **elastic responses of refined finite-element models obtained using response-spectrum analysis at the design-basis earthquake (DBE) level**.
The `value` field gives the peak response for the specified building, storey and direction (X or Y).
The building identifier links responses, input-spectrum parameters and modal properties.
The published responses comprise superstructure interstorey drift ratios and floor accelerations.

## Modal data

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

## DBE input response spectra

Each building has one DBE input spectrum. Its parameters are stored in `analysis_cases`.

| Parameter | Database column | Unit | Description |
|---|---|---|---|
| Building identifier | `model_id` | — | Anonymous building identifier, such as TB0578 |
| Earthquake level | `level` | — | `design_basis` denotes DBE |
| Spectrum family | `spectrum_family` | — | `GB50011` or `Guangdong` |
| Damping ratio | `damping_ratio` | ratio | Stored as a fraction; 0.05 means 5% |
| Maximum seismic influence coefficient | `alpha_max` | ratio | Maximum seismic influence coefficient of the input spectrum |
| Characteristic period | `characteristic_period_s` | s | Characteristic period of the input spectrum |

The corresponding spectrum points are stored in `spectra` and linked by `model_id`; see the [spectrum-point column definitions](data-specification.md#spectra--input-response-spectrum-points).

## Coordinates, units and storeys

Responses are provided in the X and Y directions. Storey numbers are consistent with the `floors` table.
Drift ratios are stored as decimals in the database and shown as percentages in figures (ratio × 100).
Accelerations are in m/s², with their type identified by `acceleration_kind`.
SQL NULL values indicate missing data; zero denotes a known numerical zero.

## Read the data with Python

`response_spectrum_period()` returns the DBE response calculation period for the selected building and modal category, in seconds.
`spectral_acceleration()` calculates spectral acceleration for the selected building directly from the spectrum-family formula and the stored parameters, in m/s².

```python
from seismic_database import Database

db = Database("data/buildings.sqlite3")
period_s = db.response_spectrum_period(
    model_id="TB0578",
    mode_role="translation_1",
)
sa_m_s2 = db.spectral_acceleration(
    model_id="TB0578",
    period_s=period_s,
)
```

The supplied period is used directly in the spectrum calculation; the supported range is 0–10 s.
