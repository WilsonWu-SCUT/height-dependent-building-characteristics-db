from __future__ import annotations

import sqlite3
from contextlib import closing
import json
import math
import struct
import zlib
from collections import Counter, defaultdict
from pathlib import Path


class DataError(ValueError):
    """A supplied table is inconsistent with its declared schema."""


class DataUnavailableError(FileNotFoundError):
    """The requested research data have not been supplied."""


def _png_structure_is_valid(path):
    """Check complete PNG chunks and CRCs; this is not a pixel-rendering check."""
    raw = path.read_bytes()
    if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
        return False
    offset, first, image_data = 8, True, False
    while offset+12 <= len(raw):
        size = struct.unpack('>I',raw[offset:offset+4])[0]
        kind = raw[offset+4:offset+8]
        end = offset+12+size
        if end > len(raw):
            return False
        payload = raw[offset+8:offset+8+size]
        crc = struct.unpack('>I',raw[offset+8+size:end])[0]
        if zlib.crc32(kind+payload)&0xffffffff != crc:
            return False
        if first:
            if kind != b'IHDR' or size != 13:
                return False
            width,height = struct.unpack('>II',payload[:8])
            if width == 0 or height == 0:
                return False
            first = False
        if kind == b'IDAT' and size:
            image_data = True
        if kind == b'IEND':
            return size == 0 and image_data and end == len(raw)
        offset = end
    return False


class Database:
    """Read a SQLite building database without modifying its stored values."""

    def __init__(self, path):
        supplied = Path(path).resolve()
        self.path = supplied/'buildings.sqlite3' if supplied.is_dir() else supplied
        self.directory = self.path.parent
        if not self.path.is_file():
            raise DataUnavailableError(f'SQLite database is missing: {self.path.name}')
        self.schema = json.loads(Path(__file__).with_name('schema.json').read_text('utf-8'))
        try:
            with closing(self._connect()) as connection:
                row = connection.execute("SELECT value FROM metadata WHERE key = 'manifest'").fetchone()
            if row is None:
                raise DataUnavailableError('Database manifest is missing')
            self.manifest = json.loads(row[0])
            if not isinstance(self.manifest, dict):
                raise ValueError('manifest must be an object')
        except (sqlite3.Error, ValueError) as exc:
            raise DataError('Invalid SQLite database or manifest') from exc
        self._cache = {}
        self._spectrum_parameters = None

    def _connect(self):
        return sqlite3.connect(self.path.as_uri()+'?mode=ro', uri=True)

    def _has_table(self, table):
        with closing(self._connect()) as connection:
            return connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone() is not None

    def read(self, table):
        """Return typed records from a declared SQLite table."""
        if table not in self.schema['tables']:
            raise DataError(f'Unknown table: {table}')
        if table not in self._cache:
            spec = self.schema['tables'][table]
            if not self._has_table(table):
                raise DataUnavailableError(f'Table is unavailable: {table}')
            try:
                with closing(self._connect()) as connection:
                    connection.row_factory = sqlite3.Row
                    columns = [r['name'] for r in connection.execute(f'PRAGMA table_info("{table}")')]
                    if set(columns) != set(spec['fields']):
                        raise DataError(f'{table}: columns must match the published schema exactly')
                    rows = connection.execute(f'SELECT * FROM "{table}" ORDER BY rowid').fetchall()
            except sqlite3.Error as exc:
                raise DataError(f'{table}: cannot read SQLite records') from exc
            result, seen = [], set()
            for number, row in enumerate(rows, 1):
                typed = {}
                for name, kind in spec['fields'].items():
                    value = row[name]
                    optional = kind.endswith('?')
                    kind = kind.rstrip('?')
                    if value is None or value == '':
                        if optional:
                            typed[name] = None
                            continue
                        raise DataError(f'{table}:{number}: {name} is required')
                    if kind == 'float':
                        if not isinstance(value, (int, float)) or not math.isfinite(value):
                            raise DataError(f'{table}:{number}: invalid {name}')
                        value = float(value)
                    elif kind == 'int':
                        if not isinstance(value, int):
                            raise DataError(f'{table}:{number}: invalid {name}')
                    elif kind == 'bool':
                        if value not in (0, 1):
                            raise DataError(f'{table}:{number}: invalid {name}')
                        value = bool(value)
                    elif not isinstance(value, str):
                        raise DataError(f'{table}:{number}: invalid {name}')
                    typed[name] = value
                key = tuple(typed[k] for k in spec['key'])
                if key in seen:
                    raise DataError(f'{table}:{number}: duplicate key')
                seen.add(key)
                result.append(typed)
            self._cache[table] = result
        return [row.copy() for row in self._cache[table]]

    def models(self, *, occupancy=None):
        if occupancy not in (None, 'residential', 'office'):
            raise DataError('occupancy must be residential or office')
        return [r for r in self.read('models') if occupancy is None or r['occupancy'] == occupancy]

    def _check_model(self, model_id):
        if model_id not in {m['model_id'] for m in self.models()}:
            raise DataError(f'Unknown anonymous model: {model_id}')

    def floors(self, model_id):
        self._check_model(model_id)
        return sorted((r for r in self.read('floors') if r['model_id'] == model_id), key=lambda r:r['storey'])

    def responses(self, model_id, *, quantity=None, direction=None):
        self._check_model(model_id)
        if direction not in (None, 'X', 'Y'):
            raise DataError('direction must be X or Y')
        if quantity not in (None, *self.schema['response_units']):
            raise DataError('Unknown response quantity')
        return [r for r in self.read('responses') if r['model_id'] == model_id
                and (quantity is None or r['quantity'] == quantity)
                and (direction is None or r['direction'] == direction)]

    def response_spectrum_period(self, model_id, mode_role):
        """Return the DBE response calculation period in seconds for this building and mode."""
        self._check_model(model_id)
        if mode_role not in self.schema['mode_roles']:
            raise DataError('Unknown modal role')
        cases = [r for r in self.read('analysis_cases')
                 if r['model_id'] == model_id]
        if not cases:
            raise DataError('DBE spectrum parameters are missing for this building')
        modes = [r for r in self.read('modes')
                 if r['model_id'] == model_id and r['mode_role'] == mode_role]
        if not modes:
            raise DataUnavailableError('Modal properties are unavailable for this building')
        mode = modes[0]
        factor = mode['response_period_reduction_factor']
        if not 0 < factor <= 1:
            raise DataError('Response period reduction factor must be in (0,1]')
        if mode['period_s'] <= 0 or mode['response_spectrum_period_s'] <= 0:
            raise DataError('Modal periods must be positive')
        if not math.isclose(mode['response_spectrum_period_s'],mode['period_s']*factor,rel_tol=1e-6,abs_tol=1e-9):
            raise DataError('Response spectrum period and period reduction factor are inconsistent')
        return mode['response_spectrum_period_s']

    def spectral_acceleration(self, model_id, period_s):
        """Evaluate this building's DBE input spectrum at the supplied period, in m/s²."""
        if not isinstance(period_s, (int, float)) or not math.isfinite(period_s) or not 0 <= period_s <= 10:
            raise DataError('period_s must be finite and within 0–10 s')
        if self._spectrum_parameters is None:
            self._spectrum_parameters = {r['model_id']:r for r in self.read('analysis_cases')}
        parameters = self._spectrum_parameters.get(model_id)
        if parameters is None:
            self._check_model(model_id)
            raise DataUnavailableError('DBE spectrum parameters are unavailable for this building')
        family, alpha_max, tg, damping = (parameters[k] for k in
            ('spectrum_family', 'alpha_max', 'characteristic_period_s', 'damping_ratio'))
        if any(value is None for value in (family, alpha_max, tg, damping)):
            raise DataUnavailableError('Input-spectrum formula parameters are incomplete')
        if alpha_max <= 0 or tg <= 0 or not 0 < damping < 1:
            raise DataError('Invalid input-spectrum formula parameters')
        t = period_s
        if family == 'GB50011':
            gamma = 0.9+(0.05-damping)/(0.3+6*damping)
            eta1 = max(0., 0.02+(0.05-damping)/(4+32*damping))
            eta2 = max(0.55, 1+(0.05-damping)/(0.08+1.6*damping))
            if t < 0.1:
                coefficient = 0.45+(eta2-0.45)*t/0.1
            elif t <= tg:
                coefficient = eta2
            elif t <= 5*tg:
                coefficient = eta2*(tg/t)**gamma
            else:
                coefficient = eta2*0.2**gamma-eta1*(min(t, 6.)-5*tg)
            coefficient = max(coefficient, 0.)
        elif family == 'Guangdong':
            eta = 1+(0.05-damping)/(0.1+(1.2 if t <= 3.5 else 1.45)*damping)
            if t < 0.1:
                coefficient = 0.45+(eta-0.45)*t/0.1
            elif t <= tg:
                coefficient = eta
            elif t <= 3.5:
                coefficient = eta*tg/t
            else:
                coefficient = eta*tg*3.5/t**2
        else:
            raise DataError('Unknown input-spectrum family')
        return coefficient*alpha_max*9810./1000.

    def validate(self, *, release=False):
        """Validate available data; release=True requires a full declared release."""
        errors, warnings, tables = [], [], {}
        availability = self.manifest.get('tables', {})
        for table, spec in self.schema['tables'].items():
            published = availability.get(table) == 'published'
            if not self._has_table(table):
                message = f'{table}: data are pending'
                (errors if published or release or table == 'models' else warnings).append(message)
                continue
            try:
                tables[table] = self.read(table)
            except DataError as exc:
                errors.append(str(exc))
                continue
            if release and not published:
                errors.append(f'{table}: not declared published')
        models = {r['model_id']:r for r in tables.get('models', [])}
        expected = self.manifest.get('expected_model_count')
        if len(models) != expected:
            errors.append(f'models: expected {expected}, found {len(models)}')
        declared_occupancy = self.manifest.get('occupancy_counts')
        if declared_occupancy is not None and dict(Counter(m['occupancy'] for m in models.values())) != declared_occupancy:
            errors.append('models: occupancy counts differ from the manifest')
        for m in models.values():
            if m['occupancy'] not in ('residential', 'office'):
                errors.append('models: invalid occupancy')
            if m['building_height_m'] <= 0 or m['storeys'] <= 0:
                errors.append('models: height and storeys must be positive')
        for name, rows in tables.items():
            if name == 'models':
                continue
            for r in rows:
                if 'model_id' in r and r['model_id'] not in models:
                    errors.append(f'{name}: unknown model_id')
                elif 'storey' in r and not 1 <= r['storey'] <= models[r['model_id']]['storeys']:
                    errors.append(f'{name}: storey outside model range')

        properties = {r['model_id']:r for r in tables.get('building_properties', [])}
        for r in properties.values():
            allowed_intensities = self.manifest.get('seismic_design_intensities', (6,7,8,9))
            if r['fortification_intensity'] not in allowed_intensities:
                errors.append('building_properties: intensity is outside the dataset range')
            if any(r[k] is not None and r[k] <= 0 for k in ('total_mass_t', 'basic_wind_pressure_kpa')):
                errors.append('building_properties: nonpositive mass or wind pressure')
            accelerations = {6:(.05,), 7:(.10,.15), 8:(.20,.30), 9:(.40,)}
            if not any(math.isclose(r['design_acceleration_g'], v, abs_tol=1e-8)
                       for v in accelerations.get(r['fortification_intensity'], ())):
                errors.append('building_properties: intensity and design acceleration are inconsistent')

        floor_rows = tables.get('floors', [])
        floor_keys = {(r['model_id'], r['storey']) for r in floor_rows}
        for r in floor_rows:
            if any(r[k] is not None and r[k] <= 0 for k in ('storey_height_m', 'elevation_m', 'mass_t')):
                errors.append('floors: nonpositive geometry or mass')
        for name in ('responses', 'materials_floor'):
            if 'floors' in tables:
                for r in tables.get(name, []):
                    if (r['model_id'], r['storey']) not in floor_keys:
                        errors.append(f'{name}: storey is missing from floors')
        for mid, model in models.items():
            rows = sorted((r for r in floor_rows if r['model_id'] == mid), key=lambda r:r['storey'])
            if release and len(rows) != model['storeys']:
                errors.append('floors: incomplete model coverage')
            if rows and all(r['storey_height_m'] is not None and r['elevation_m'] is not None for r in rows):
                total = 0.
                for r in rows:
                    total += r['storey_height_m']
                    if not math.isclose(total, r['elevation_m'], rel_tol=1e-5, abs_tol=1e-5):
                        errors.append('floors: heights and elevations disagree')
                if len(rows) == model['storeys'] and not math.isclose(total, model['building_height_m'], rel_tol=1e-4, abs_tol=.001):
                    errors.append('floors: total height differs from model height')

        cases = {r['model_id']:r for r in tables.get('analysis_cases', [])}
        roles = set(self.schema['mode_roles'])
        modal_roles = defaultdict(set)
        for r in tables.get('modes', []):
            modal_roles[r['model_id']].add(r['mode_role'])
            if r['mode_role'] not in roles or r['period_s'] <= 0:
                errors.append('modes: invalid modal role or period')
            if any(r[k] is not None and not 0 <= r[k] <= 1 for k in ('mass_participation_x','mass_participation_y')):
                errors.append('modes: mass participation must be a fraction')
            if r['direction_angle_deg'] is not None and not 0 <= r['direction_angle_deg'] < 360:
                errors.append('modes: invalid direction angle')
            if 'analysis_cases' in tables and r['model_id'] not in cases:
                errors.append('modes: missing DBE spectrum parameters')
            if not 0 < r['period_reduction_factor'] < 1:
                errors.append('modes: reference period reduction factor must be in (0,1)')
            if not 0 < r['response_period_reduction_factor'] <= 1:
                errors.append('modes: response period reduction factor must be in (0,1]')
            for period, factor, label in (
                    ('reference_spectrum_period_s','period_reduction_factor','reference'),
                    ('response_spectrum_period_s','response_period_reduction_factor','response')):
                if r[period] <= 0:
                    errors.append('modes: spectrum periods must be positive')
                if not math.isclose(r[period],r['period_s']*r[factor],rel_tol=1e-6,abs_tol=1e-9):
                    errors.append(f'modes: {label} spectrum period and period reduction factor are inconsistent')
        if release:
            for key in cases:
                if modal_roles[key] != roles:
                    errors.append('modes: each building needs exactly the five specified roles')

        spectra = defaultdict(list)
        for r in tables.get('spectra', []):
            spectra[r['model_id']].append(r)
            if r['period_s'] < 0 or r['sa_m_s2'] < 0 or not 0 < r['damping_ratio'] < 1:
                errors.append('spectra: invalid ordinate or damping')
        for c in cases.values():
            points = spectra.get(c['model_id'], [])
            if len(points) < 2:
                errors.append('analysis_cases: missing spectrum ordinates')
            if any(not math.isclose(p['damping_ratio'], c['damping_ratio'], abs_tol=1e-9) for p in points):
                errors.append('analysis_cases: spectrum damping differs from building damping')
            if not 0 < c['damping_ratio'] < 1:
                errors.append('analysis_cases: invalid damping')
            if c['level'] != 'design_basis':
                errors.append('analysis_cases: level must be design_basis (DBE)')

        response_keys = set()
        response_quantities = self.manifest.get('available_response_quantities', list(self.schema['response_units']))
        if (not isinstance(response_quantities, list) or not response_quantities
                or any(q not in self.schema['response_units'] for q in response_quantities)):
            errors.append('manifest: invalid available_response_quantities')
            response_quantities = list(self.schema['response_units'])
        for r in tables.get('responses', []):
            response_keys.add((r['model_id'],r['storey'],r['direction'],r['quantity']))
            if r['direction'] not in ('X','Y') or self.schema['response_units'].get(r['quantity']) != r['unit']:
                errors.append('responses: invalid direction, quantity, or unit')
            if r['quantity'] == 'acceleration' and r['acceleration_kind'] not in ('equivalent_inertia','absolute_pfa'):
                errors.append('responses: acceleration definition is required')
            if r['quantity'] != 'acceleration' and r['acceleration_kind'] is not None:
                errors.append('responses: acceleration definition on another response quantity')
            if 'analysis_cases' in tables and r['model_id'] not in cases:
                errors.append('responses: missing DBE spectrum parameters')
            if r['value'] is not None and r['value'] < 0:
                errors.append('responses: peak magnitude cannot be negative')

        floor_materials = defaultdict(lambda:[0.,0.,0.])
        floor_areas = defaultdict(float)
        material_fields = ('concrete_m3','reinforcement_kg','structural_steel_kg')
        for r in tables.get('materials_floor', []):
            if r['floor_area_m2'] <= 0:
                errors.append('materials_floor: floor area must be positive')
            else:
                floor_areas[r['model_id']] += r['floor_area_m2']
            for i,k in enumerate(material_fields):
                if r[k] is None:
                    if release:
                        errors.append('materials_floor: missing material quantity')
                elif r[k] < 0:
                    errors.append('materials_floor: negative material quantity')
                else:
                    floor_materials[r['model_id']][i] += r[k]
        for r in tables.get('materials_building', []):
            if any(r[k] is None or r[k] < 0 for k in material_fields) or r['above_ground_area_m2'] <= 0:
                errors.append('materials_building: invalid material total or area')
                continue
            if 'materials_floor' in tables:
                if not math.isclose(r['above_ground_area_m2'],floor_areas[r['model_id']],rel_tol=1e-9,abs_tol=.01):
                    errors.append('materials_building: floor area sum differs from building area')
                for i,k in enumerate(material_fields):
                    if not math.isclose(r[k],floor_materials[r['model_id']][i],rel_tol=1e-5,abs_tol=1e-6):
                        errors.append('materials_building: floor sum differs from building total')
            concrete, rebar, steel = (r[k] for k in material_fields)
            combined = rebar+steel
            if combined <= 0 or concrete <= 0:
                errors.append('materials_building: material-intensity denominator is undefined')
                continue
            fraction = steel/combined
            composition = 'low' if fraction < .1 else 'intermediate' if fraction < .5 else 'high'
            if r['steel_composition_class'] not in ('low','intermediate','high'):
                errors.append('materials_building: unknown steel composition class')
            elif r['steel_composition_class'] != composition:
                errors.append('materials_building: incorrect building-level steel class')
            if not math.isclose(r['structural_steel_fraction'],fraction,rel_tol=1e-6,abs_tol=1e-9):
                errors.append('materials_building: inconsistent structural steel fraction')
            steel_class = r['steel_composition_class']
            if models[r['model_id']]['occupancy'] == 'residential' and steel_class != 'low':
                errors.append('materials_building: residential steel composition class must be low')
            derived = (concrete/r['above_ground_area_m2'], combined/concrete if steel_class == 'low' else rebar/concrete,
                       0. if steel_class == 'low' else steel/r['above_ground_area_m2'])
            for key, value in zip(('yc_m3_m2','yr_kg_m3','ys_kg_m2'),derived):
                if r[key] is None or not math.isclose(r[key],value,rel_tol=1e-5,abs_tol=1e-8):
                    errors.append(f'materials_building: inconsistent {key}')

        for r in tables.get('images', []):
            image = (self.directory/r['relative_path']).resolve()
            if not image.is_relative_to(self.directory) or image.name != r['model_id']+'.png':
                errors.append('images: use a confined anonymous model_id.png path')
            elif not image.is_file():
                errors.append('images: referenced PNG is missing')
            elif not _png_structure_is_valid(image):
                errors.append('images: incomplete PNG or invalid chunk CRC')
        if release:
            for name in ('building_properties','materials_building','images'):
                if {r['model_id'] for r in tables.get(name,[])} != set(models):
                    errors.append(f'{name}: incomplete model coverage')
            if {(r['model_id'],r['storey']) for r in tables.get('materials_floor',[])} != floor_keys:
                errors.append('materials_floor: incomplete storey coverage')
            if set(cases) != set(models):
                errors.append('analysis_cases: incomplete model coverage')
            for mid, storey in floor_keys:
                for direction in ('X','Y'):
                    for quantity in response_quantities:
                        if (mid,storey,direction,quantity) not in response_keys:
                            errors.append('responses: incomplete X/Y quantity coverage')
        return {'ok':not errors,'release_check':release,'counts':{k:len(v) for k,v in tables.items()},
                'errors':sorted(set(errors)), 'warnings':sorted(set(warnings))}
