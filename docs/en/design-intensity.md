# Seismic design conditions

[中文](../zh/design-intensity.md) · [Field definitions](data-specification.md)

`fortification_intensity` is the seismic design intensity. `design_acceleration_g` is the design basic ground acceleration, expressed in units of gravitational acceleration g; it corresponds to the DBE ground acceleration in this database. The explorer labels it **DBE ground acceleration**.

| Seismic design intensity | Design basic ground acceleration |
|---|---|
| 6 | 0.05g |
| 7 | 0.10g, 0.15g |
| 8 | 0.20g, 0.30g |

Read the two columns separately: buildings with the same design intensity can have different design basic ground accelerations.

The input response spectrum is linked by the building identifier `model_id`. The spectrum's maximum seismic influence coefficient and the design basic ground acceleration are defined separately. Basic wind pressure is provided by `basic_wind_pressure_kpa`.
