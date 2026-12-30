# Data contribution guide

[中文](../zh/publishing.md) · [Field definitions](data-specification.md) · [Material quantities and intensities](material-quantities.md)

Use the catalog's existing anonymous `model_id` values and organize contributed SQLite tables according to the [SQL schema](../../templates/schema.sql) and field definitions. Data comprise building- and storey-level records from refined models. Use anonymous static PNGs for building illustrations.

Before submitting, check units, X/Y directions, building and storey links, input spectra and damping. Verify that storey material quantities and floor areas sum to their building totals. Use SQL NULL for missing values and 0 for known numerical zeros. Response quantities follow the database manifest, with X and Y records for each building.

```console
python -m unittest discover -s tests -v
python -m seismic_database validate data/buildings.sqlite3
python -m seismic_database validate data/buildings.sqlite3 --release
```

`validate` checks the supplied tables; `--release` also checks complete data coverage.
The database's `metadata` table stores the manifest, and [data/manifest.json](../../data/manifest.json) provides the same manifest for browsing. Homepage examples are read through SQLite views.

Keep published building identifiers stable. When changing the data, update the dataset version, release information and citation details.
