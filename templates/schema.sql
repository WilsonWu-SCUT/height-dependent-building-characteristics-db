PRAGMA foreign_keys = ON;

CREATE TABLE metadata (key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL);

CREATE TABLE "models" (
    "model_id" TEXT NOT NULL,
    "occupancy" TEXT NOT NULL,
    "building_height_m" REAL NOT NULL,
    "storeys" INTEGER NOT NULL,
    PRIMARY KEY ("model_id")
);

CREATE TABLE "building_properties" (
    "model_id" TEXT NOT NULL,
    "structure_system" TEXT NOT NULL,
    "total_mass_t" REAL,
    "fortification_intensity" INTEGER NOT NULL,
    "design_acceleration_g" REAL NOT NULL,
    "basic_wind_pressure_kpa" REAL,
    PRIMARY KEY ("model_id"),
    FOREIGN KEY (model_id) REFERENCES models(model_id)
);

CREATE TABLE "floors" (
    "model_id" TEXT NOT NULL,
    "storey" INTEGER NOT NULL,
    "storey_height_m" REAL,
    "elevation_m" REAL,
    "mass_t" REAL,
    PRIMARY KEY ("model_id", "storey"),
    FOREIGN KEY (model_id) REFERENCES models(model_id)
);

CREATE TABLE "modes" (
    "model_id" TEXT NOT NULL,
    "mode_role" TEXT NOT NULL,
    "mode_index" INTEGER NOT NULL,
    "period_s" REAL NOT NULL,
    "period_reduction_factor" REAL NOT NULL,
    "reference_spectrum_period_s" REAL NOT NULL,
    "response_period_reduction_factor" REAL NOT NULL,
    "response_spectrum_period_s" REAL NOT NULL,
    "mass_participation_x" REAL,
    "mass_participation_y" REAL,
    "direction_angle_deg" REAL,
    PRIMARY KEY ("model_id", "mode_role"),
    FOREIGN KEY (model_id) REFERENCES models(model_id),
    FOREIGN KEY (model_id) REFERENCES analysis_cases(model_id)
);

CREATE TABLE "analysis_cases" (
    "model_id" TEXT NOT NULL,
    "level" TEXT NOT NULL,
    "damping_ratio" REAL NOT NULL,
    "alpha_max" REAL,
    "characteristic_period_s" REAL,
    "spectrum_family" TEXT,
    PRIMARY KEY ("model_id"),
    FOREIGN KEY (model_id) REFERENCES models(model_id)
);

CREATE TABLE "spectra" (
    "model_id" TEXT NOT NULL,
    "period_s" REAL NOT NULL,
    "sa_m_s2" REAL NOT NULL,
    "damping_ratio" REAL NOT NULL,
    PRIMARY KEY ("model_id", "period_s"),
    FOREIGN KEY (model_id) REFERENCES models(model_id)
);

CREATE TABLE "responses" (
    "model_id" TEXT NOT NULL,
    "storey" INTEGER NOT NULL,
    "direction" TEXT NOT NULL,
    "quantity" TEXT NOT NULL,
    "acceleration_kind" TEXT,
    "unit" TEXT NOT NULL,
    "value" REAL,
    PRIMARY KEY ("model_id", "storey", "direction", "quantity", "acceleration_kind"),
    FOREIGN KEY (model_id) REFERENCES models(model_id),
    FOREIGN KEY (model_id) REFERENCES analysis_cases(model_id),
    FOREIGN KEY (model_id, storey) REFERENCES floors(model_id, storey)
);

CREATE TABLE "materials_floor" (
    "model_id" TEXT NOT NULL,
    "storey" INTEGER NOT NULL,
    "floor_area_m2" REAL NOT NULL,
    "concrete_m3" REAL,
    "reinforcement_kg" REAL,
    "structural_steel_kg" REAL,
    PRIMARY KEY ("model_id", "storey"),
    FOREIGN KEY (model_id) REFERENCES models(model_id),
    FOREIGN KEY (model_id, storey) REFERENCES floors(model_id, storey)
);

CREATE TABLE "materials_building" (
    "model_id" TEXT NOT NULL,
    "concrete_m3" REAL,
    "reinforcement_kg" REAL,
    "structural_steel_kg" REAL,
    "above_ground_area_m2" REAL NOT NULL,
    "steel_composition_class" TEXT NOT NULL,
    "yc_m3_m2" REAL,
    "yr_kg_m3" REAL,
    "ys_kg_m2" REAL,
    "structural_steel_fraction" REAL NOT NULL,
    PRIMARY KEY ("model_id"),
    FOREIGN KEY (model_id) REFERENCES models(model_id)
);

CREATE TABLE "images" (
    "model_id" TEXT NOT NULL,
    "relative_path" TEXT NOT NULL,
    PRIMARY KEY ("model_id"),
    FOREIGN KEY (model_id) REFERENCES models(model_id)
);

CREATE UNIQUE INDEX responses_identity ON responses(model_id, storey, direction, quantity, COALESCE(acceleration_kind, ''));

CREATE VIEW illustration_cases AS SELECT * FROM analysis_cases WHERE model_id IN ('TB0103', 'TB0162', 'TB0272', 'TB0361', 'TB0129', 'TB0245', 'TB0578', 'TB0400');

CREATE VIEW illustration_modes AS SELECT * FROM modes WHERE model_id IN ('TB0103', 'TB0162', 'TB0272', 'TB0361', 'TB0129', 'TB0245', 'TB0578', 'TB0400') AND mode_role = 'translation_1';

CREATE VIEW illustration_profiles AS SELECT r.model_id, r.storey, f.elevation_m, r.direction, r.value AS idr FROM responses r JOIN floors f USING(model_id, storey) WHERE r.quantity = 'idr' AND r.model_id IN ('TB0103', 'TB0162', 'TB0272', 'TB0361', 'TB0129', 'TB0245', 'TB0578', 'TB0400');
