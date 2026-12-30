from pathlib import Path
import sqlite3
from contextlib import closing
import json
import tempfile
import unittest
import struct
import zlib

from seismic_database import Database, DataError, DataUnavailableError


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT/'seismic_database/schema.json').read_text('utf-8'))


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.manifest = {'status':'test_fixture','expected_model_count':1,
                         'tables':{t:'pending' for t in SCHEMA['tables']}}
        self.write('models',[dict(model_id='TB0001',occupancy='office',building_height_m=3,storeys=1)])

    def save_manifest(self):
        with closing(sqlite3.connect(self.directory/'buildings.sqlite3')) as con, con:
            con.execute('CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT)')
            con.execute('INSERT OR REPLACE INTO metadata VALUES (?, ?)', ('manifest', json.dumps(self.manifest)))

    def write(self, table, rows):
        fields = SCHEMA['tables'][table]['fields']
        types = {'str':'TEXT', 'float':'REAL', 'int':'INTEGER', 'bool':'INTEGER'}
        with closing(sqlite3.connect(self.directory/'buildings.sqlite3')) as con, con:
            con.execute(f'DROP TABLE IF EXISTS "{table}"')
            columns = ', '.join('"'+name+'" '+types[kind.rstrip('?')] for name, kind in fields.items())
            con.execute(f'CREATE TABLE "{table}" ({columns})')
            sql = f'INSERT INTO "{table}" VALUES ('+','.join('?' for _ in fields)+')'
            con.executemany(sql, [tuple(row.get(name) for name in fields) for row in rows])
        self.manifest['tables'][table] = 'published'
        self.save_manifest()

    def db(self):
        return Database(self.directory)

    def response(self, **updates):
        row = dict(model_id='TB0001',storey=1,direction='X',quantity='idr',
                   acceleration_kind=None,unit='ratio',value=.002)
        return {**row,**updates}

    def spectra(self):
        self.write('spectra',[dict(model_id='TB0001',period_s=0,sa_m_s2=1,damping_ratio=.05),
                              dict(model_id='TB0001',period_s=2,sa_m_s2=3,damping_ratio=.05)])

    def full_fixture(self):
        self.write('building_properties',[dict(model_id='TB0001',structure_system='shear_wall',
            total_mass_t=200,
            fortification_intensity=7,design_acceleration_g=.1,basic_wind_pressure_kpa=.5)])
        self.write('floors',[dict(model_id='TB0001',storey=1,storey_height_m=3,elevation_m=3,
                                 mass_t=200)])
        self.write('modes',[dict(model_id='TB0001',mode_role=role,mode_index=i+1,
            period_s=1,period_reduction_factor=.9,reference_spectrum_period_s=.9,
            response_period_reduction_factor=.9,response_spectrum_period_s=.9,
            mass_participation_x=.3,mass_participation_y=.2,direction_angle_deg=0)
            for i,role in enumerate(SCHEMA['mode_roles'])])
        self.spectra()
        self.write('analysis_cases',[dict(model_id='TB0001',
                                          level='design_basis',damping_ratio=.05,alpha_max=.2,characteristic_period_s=.4,spectrum_family='GB50011')])
        responses = []
        for direction in ('X','Y'):
            for quantity,unit in SCHEMA['response_units'].items():
                responses.append(self.response(direction=direction,quantity=quantity,unit=unit,
                    acceleration_kind='equivalent_inertia' if quantity == 'acceleration' else None))
        self.write('responses',responses)
        self.write('materials_floor',[dict(model_id='TB0001',storey=1,floor_area_m2=100,concrete_m3=30,
                                          reinforcement_kg=3000,structural_steel_kg=100)])
        self.write('materials_building',[dict(model_id='TB0001',concrete_m3=30,reinforcement_kg=3000,
            structural_steel_kg=100,above_ground_area_m2=100,steel_composition_class='low',structural_steel_fraction=100/3100,
            yc_m3_m2=.3,yr_kg_m3=3100/30,ys_kg_m2=0)])
        def chunk(kind,payload):
            return struct.pack('>I',len(payload))+kind+payload+struct.pack('>I',zlib.crc32(kind+payload)&0xffffffff)
        png = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))
               +chunk(b'IDAT',zlib.compress(b'\x00\xff\xff\xff'))+chunk(b'IEND',b''))
        (self.directory/'TB0001.png').write_bytes(png)
        self.write('images',[dict(model_id='TB0001',relative_path='TB0001.png')])

    def test_real_catalog_has_exact_cohort_and_two_occupancies(self):
        db = Database(ROOT/'data')
        self.assertEqual(len(db.models()),600)
        self.assertEqual(len(db.models(occupancy='residential')),345)
        self.assertEqual(len(db.models(occupancy='office')),255)
        self.assertTrue(db.validate()['ok'])

    def test_declared_occupancy_counts_are_checked(self):
        self.manifest['occupancy_counts'] = {'residential':1}
        self.save_manifest()
        self.assertIn('models: occupancy counts differ from the manifest',self.db().validate()['errors'])

    def test_published_release_has_complete_declared_response_coverage(self):
        self.assertEqual(Database(ROOT/'data').validate(release=True)['errors'],[])

    def test_release_does_not_require_unreleased_response_quantities(self):
        self.full_fixture()
        self.manifest['available_response_quantities'] = ['idr','acceleration']
        self.write('responses',[r for r in self.db().read('responses') if r['quantity']!='displacement'])
        self.assertEqual(self.db().validate(release=True)['errors'],[])

    def test_release_requires_both_directions_of_each_declared_quantity(self):
        self.full_fixture()
        self.manifest['available_response_quantities'] = ['idr','acceleration']
        self.write('responses',[r for r in self.db().read('responses') if r['quantity']=='idr' or
                               (r['quantity']=='acceleration' and r['direction']=='X')])
        self.assertIn('responses: incomplete X/Y quantity coverage',self.db().validate(release=True)['errors'])

    def test_empty_response_quantity_declaration_is_rejected(self):
        self.full_fixture()
        self.manifest['available_response_quantities'] = []
        self.write('responses',[])
        self.assertIn('manifest: invalid available_response_quantities',self.db().validate(release=True)['errors'])

    def test_pending_response_raises_instead_of_returning_zeros(self):
        with self.assertRaises(DataUnavailableError):
            self.db().responses('TB0001')

    def test_duplicate_model_is_rejected(self):
        row = self.db().models()[0]
        self.write('models',[row,row])
        with self.assertRaises(DataError):
            self.db().models()

    def test_unexpected_column_is_rejected(self):
        with closing(sqlite3.connect(self.directory/'buildings.sqlite3')) as con, con:
            con.execute('ALTER TABLE models ADD COLUMN unrecognized_field TEXT')
        with self.assertRaises(DataError):
            self.db().read('models')

    def test_nonfinite_value_is_rejected(self):
        self.write('models',[dict(model_id='TB0001',occupancy='office',building_height_m='nan',storeys=1)])
        with self.assertRaises(DataError):
            self.db().models()

    def test_unknown_table_cannot_be_used_as_file_path(self):
        with self.assertRaises(DataError):
            self.db().read('../private')

    def test_unknown_model_and_non_xy_direction_are_rejected(self):
        with self.assertRaises(DataError):
            self.db().responses('missing')
        with self.assertRaises(DataError):
            self.db().responses('TB0001',direction='T1')

    def test_stored_response_is_not_rescaled_on_read(self):
        self.write('responses',[self.response()])
        self.assertAlmostEqual(self.db().responses('TB0001')[0]['value'],.002)




    def test_acceleration_definition_is_required(self):
        self.write('responses',[self.response(quantity='acceleration',unit='m/s2')])
        self.assertIn('responses: acceleration definition is required',self.db().validate()['errors'])

    def test_unrecognized_response_columns_are_not_accepted(self):
        self.write('responses', [self.response()])
        with closing(sqlite3.connect(self.directory/'buildings.sqlite3')) as con, con:
            con.execute('ALTER TABLE responses ADD COLUMN unrecognized_field REAL')
        with self.assertRaises(DataError):
            self.db().responses('TB0001')

    def formula_case(self, family='GB50011', damping=.05):
        self.write('analysis_cases', [dict(model_id='TB0001',
            level='design_basis', damping_ratio=damping, alpha_max=.2,
            characteristic_period_s=.4, spectrum_family=family)])

    def test_gb_formula_uses_parameters_without_tabulated_points(self):
        self.formula_case()
        db = self.db()
        for period, coefficient in [(0, .45), (.05, .725), (.1, 1), (.4, 1),
                                    (1, .4**.9), (2, .2**.9), (6, .2**.9-.02*4),
                                    (10, .2**.9-.02*4)]:
            with self.subTest(period=period):
                self.assertAlmostEqual(db.spectral_acceleration('TB0001', period), coefficient*.2*9.81, places=13)

    def test_guangdong_formula_breakpoints_and_damping(self):
        for damping in (.05, .06):
            self.formula_case('Guangdong', damping)
            db = self.db()
            for period in (0, .05, .1, .4, 1, 3.5, 3.50001, 7, 10):
                with self.subTest(period=period, damping=damping):
                    eta = 1+(.05-damping)/(.1+(1.2 if period<=3.5 else 1.45)*damping)
                    expected = (.45+(eta-.45)*period/.1 if period<.1 else eta if period<=.4
                                else eta*.4/period if period<=3.5 else eta*.4*3.5/period**2)
                    self.assertAlmostEqual(db.spectral_acceleration('TB0001', period), expected*.2*9.81, places=13)

    def test_formula_rejects_invalid_periods_and_unknown_building(self):
        self.formula_case()
        for period in (-.1, 10.1, float('nan'), float('inf')):
            with self.subTest(period=period), self.assertRaises(DataError):
                self.db().spectral_acceleration('TB0001', period)
        with self.assertRaises(DataError):
            self.db().spectral_acceleration('missing', 1)

    def test_formula_requires_supported_complete_unique_parameters(self):
        self.formula_case('unsupported')
        with self.assertRaises(DataError):
            self.db().spectral_acceleration('TB0001', 1)
        self.formula_case()
        rows = self.db().read('analysis_cases')
        rows[0]['alpha_max'] = None
        self.write('analysis_cases', rows)
        with self.assertRaises(DataUnavailableError):
            self.db().spectral_acceleration('TB0001', 1)
        self.formula_case()
        rows = self.db().read('analysis_cases')
        self.write('analysis_cases', rows+[{**rows[0], 'alpha_max':.3}])
        with self.assertRaises(DataError):
            self.db().spectral_acceleration('TB0001', 1)

    def test_formula_selects_each_buildings_parameters(self):
        self.formula_case()
        models = self.db().models()
        self.manifest['expected_model_count'] = 2
        self.write('models', models+[{**models[0], 'model_id':'TB0002'}])
        parameters = self.db().read('analysis_cases')
        self.write('analysis_cases', parameters+[{**parameters[0], 'model_id':'TB0002', 'alpha_max':.3}])
        db = self.db()
        self.assertAlmostEqual(db.spectral_acceleration(model_id='TB0001', period_s=.4), .2*9.81)
        self.assertAlmostEqual(db.spectral_acceleration(model_id='TB0002', period_s=.4), .3*9.81)

    def test_database_connections_are_read_only(self):
        db = self.db()
        with closing(db._connect()) as con, self.assertRaises(sqlite3.OperationalError):
            con.execute('DELETE FROM models')
        self.assertEqual(len(self.db().models()), 1)

    def test_missing_database_is_not_created(self):
        missing = self.directory/'missing.sqlite3'
        with self.assertRaises(DataUnavailableError):
            Database(missing)
        self.assertFalse(missing.exists())

    def test_fully_populated_consistent_fixture_passes(self):
        self.full_fixture()
        self.assertEqual(self.db().validate(release=True)['errors'],[])

    def test_intensity_outside_dataset_range_is_rejected(self):
        self.full_fixture()
        self.manifest['seismic_design_intensities'] = [6,7,8]
        rows = self.db().read('building_properties')
        rows[0]['fortification_intensity'] = 9
        rows[0]['design_acceleration_g'] = .4
        self.write('building_properties',rows)
        self.assertIn('building_properties: intensity is outside the dataset range',self.db().validate()['errors'])

    def test_reference_period_reduction_factor_one_blocks_release(self):
        self.full_fixture()
        rows = self.db().read('modes')
        rows[0]['period_reduction_factor'] = 1
        rows[0]['reference_spectrum_period_s'] = rows[0]['period_s']
        self.write('modes',rows)
        self.assertFalse(self.db().validate(release=True)['ok'])

    def test_response_period_reduction_factor_one_is_valid(self):
        self.full_fixture()
        modes = self.db().read('modes')
        for mode in modes:
            mode['response_period_reduction_factor'] = 1
            mode['response_spectrum_period_s'] = mode['period_s']
        self.write('modes',modes)
        db = self.db()
        self.assertEqual(db.validate(release=True)['errors'],[])
        self.assertAlmostEqual(db.read('modes')[0]['reference_spectrum_period_s'],.9)
        self.assertAlmostEqual(db.response_spectrum_period('TB0001','translation_1'),1.)

    def test_response_factor_point_99_is_preserved(self):
        self.full_fixture()
        modes = self.db().read('modes')
        for mode in modes:
            mode['response_period_reduction_factor'] = .99
            mode['response_spectrum_period_s'] = mode['period_s']*.99
        self.write('modes',modes)
        db = self.db()
        self.assertTrue(db.validate(release=True)['ok'])
        self.assertAlmostEqual(db.response_spectrum_period('TB0001','translation_1'),.99)

    def test_invalid_response_period_reduction_factor_is_rejected(self):
        self.full_fixture()
        for factor in (0,-.1,1.01):
            with self.subTest(factor=factor):
                modes = self.db().read('modes')
                modes[0]['response_period_reduction_factor'] = factor
                self.write('modes',modes)
                db = self.db()
                self.assertIn('modes: response period reduction factor must be in (0,1]',db.validate()['errors'])
                with self.assertRaises(DataError):
                    db.response_spectrum_period('TB0001','translation_1')

    def test_period_reduction_factors_have_explicit_numerators_and_denominator(self):
        self.full_fixture()
        modes = self.db().read('modes')
        mode = modes[0]
        mode.update(period_s=2,reference_spectrum_period_s=1.8,
                    response_period_reduction_factor=1,response_spectrum_period_s=2)
        self.write('modes',modes)
        db = self.db()
        self.assertTrue(db.validate(release=True)['ok'])
        self.assertAlmostEqual(mode['reference_spectrum_period_s']/mode['period_s'],mode['period_reduction_factor'])
        self.assertAlmostEqual(mode['response_spectrum_period_s']/mode['period_s'],mode['response_period_reduction_factor'])
        self.assertAlmostEqual(db.response_spectrum_period('TB0001',mode['mode_role']),2)

    def test_one_spectrum_parameter_record_is_required_per_building(self):
        self.full_fixture()
        rows = self.db().read('analysis_cases')
        self.write('analysis_cases', rows+[{**rows[0], 'alpha_max':.3}])
        with self.assertRaisesRegex(DataError, 'duplicate key'):
            self.db().read('analysis_cases')

    def test_complete_modal_coverage_is_required_per_building(self):
        self.full_fixture()
        rows = self.db().read('modes')
        self.write('modes', [r for r in rows if r['mode_role'] != 'torsion_1'])
        self.assertIn('modes: each building needs exactly the five specified roles',
                      self.db().validate(release=True)['errors'])

    def test_response_period_api_requires_only_building_and_mode(self):
        self.full_fixture()
        self.assertAlmostEqual(self.db().response_spectrum_period('TB0001', 'translation_1'), .9)
        self.assertEqual(len(self.db().responses('TB0001', quantity='idr', direction='X')), 1)

    def test_published_sqlite_enforces_building_record_uniqueness(self):
        import shutil
        path = self.directory/'published.sqlite3'
        shutil.copyfile(ROOT/'data/buildings.sqlite3', path)
        with closing(sqlite3.connect(path)) as con:
            for table in ('analysis_cases', 'modes', 'responses'):
                with self.subTest(table=table), self.assertRaises(sqlite3.IntegrityError):
                    con.execute(f'INSERT INTO "{table}" SELECT * FROM "{table}" LIMIT 1')
                con.rollback()

    def test_inconsistent_response_spectrum_period_is_rejected(self):
        self.full_fixture()
        modes = self.db().read('modes')
        modes[0]['response_spectrum_period_s'] = .5
        self.write('modes',modes)
        self.assertIn('modes: response spectrum period and period reduction factor are inconsistent',self.db().validate()['errors'])
        with self.assertRaises(DataError):
            self.db().response_spectrum_period('TB0001','translation_1')

    def test_response_reader_retains_all_storeys(self):
        self.write('models',[dict(model_id='TB0001',occupancy='office',building_height_m=30,storeys=10)])
        self.write('responses',[self.response(storey=i,value=i*.0001) for i in range(1,11)])
        rows = self.db().responses('TB0001',quantity='idr',direction='X')
        self.assertEqual({r['storey'] for r in rows},set(range(1,11)))
        self.assertAlmostEqual(next(r['value'] for r in rows if r['storey']==10),.001)

    def test_unknown_demand_level_is_rejected(self):
        self.full_fixture()
        rows = self.db().read('analysis_cases')
        rows[0]['level'] = 'unknown_level'
        self.write('analysis_cases',rows)
        self.assertIn('analysis_cases: level must be design_basis (DBE)',self.db().validate()['errors'])


    def test_nonpositive_material_floor_area_is_rejected(self):
        self.full_fixture()
        for area in (0,-1):
            with self.subTest(area=area):
                rows = self.db().read('materials_floor')
                rows[0]['floor_area_m2'] = area
                self.write('materials_floor',rows)
                self.assertIn('materials_floor: floor area must be positive',self.db().validate()['errors'])

    def test_material_floor_area_sum_is_reconciled(self):
        self.full_fixture()
        rows = self.db().read('materials_floor')
        rows[0]['floor_area_m2'] = 99
        self.write('materials_floor',rows)
        self.assertIn('materials_building: floor area sum differs from building area',self.db().validate()['errors'])

    def test_material_floor_totals_are_reconciled(self):
        self.full_fixture()
        rows = self.db().read('materials_floor')
        rows[0]['concrete_m3'] = 29
        self.write('materials_floor',rows)
        self.assertIn('materials_building: floor sum differs from building total',self.db().validate()['errors'])

    def test_low_steel_class_preserves_steel_and_uses_paper_denominators(self):
        self.full_fixture()
        row = self.db().read('materials_building')[0]
        self.assertEqual(row['structural_steel_kg'],100)
        self.assertAlmostEqual(row['yr_kg_m3'],3100/30)
        self.assertEqual(row['ys_kg_m2'],0)
        self.assertTrue(self.db().validate()['ok'])

    def test_steel_composition_class_must_match_material_quantities(self):
        self.full_fixture()
        rows = self.db().read('materials_building')
        rows[0]['steel_composition_class'] = 'intermediate'
        self.write('materials_building',rows)
        self.assertIn('materials_building: incorrect building-level steel class',self.db().validate()['errors'])

    def test_inconsistent_structural_steel_fraction_is_rejected(self):
        self.full_fixture()
        rows = self.db().read('materials_building')
        rows[0]['structural_steel_fraction'] = .2
        self.write('materials_building',rows)
        self.assertIn('materials_building: inconsistent structural steel fraction',self.db().validate()['errors'])

    def test_unknown_steel_composition_class_is_rejected(self):
        self.full_fixture()
        rows = self.db().read('materials_building')
        rows[0]['steel_composition_class'] = 'unknown'
        self.write('materials_building',rows)
        self.assertIn('materials_building: unknown steel composition class',self.db().validate()['errors'])

    def test_modal_mass_percentage_is_not_accepted_as_fraction(self):
        self.full_fixture()
        rows = self.db().read('modes')
        rows[0]['mass_participation_x'] = 68.06
        self.write('modes',rows)
        self.assertIn('modes: mass participation must be a fraction',self.db().validate()['errors'])

    def test_missing_value_is_distinct_from_a_numerical_zero(self):
        self.write('responses',[self.response(value=None)])
        row = self.db().read('responses')[0]
        self.assertIsNone(row['value'])
        self.assertTrue(self.db().validate()['ok'])

    def test_image_path_cannot_escape_data_directory(self):
        self.write('images',[dict(model_id='TB0001',relative_path='../TB0001.png')])
        self.assertIn('images: use a confined anonymous model_id.png path',self.db().validate()['errors'])

    def test_truncated_image_is_rejected(self):
        self.full_fixture()
        (self.directory/'TB0001.png').write_bytes(b'\x89PNG\r\n\x1a\n')
        self.assertIn('images: incomplete PNG or invalid chunk CRC',self.db().validate()['errors'])

    def test_illustration_views_match_the_full_database(self):
        db = Database(ROOT/'data/buildings.sqlite3')
        models = {m['model_id']:m for m in db.models()}
        values = {(r['model_id'],r['storey'],r['direction']):r['value']
                  for r in db.read('responses') if r['quantity']=='idr'}
        elevations = {(r['model_id'],r['storey']):r['elevation_m'] for r in db.read('floors')}
        with closing(db._connect()) as con:
            con.row_factory = sqlite3.Row
            rows = [dict(r) for r in con.execute('SELECT * FROM illustration_profiles')]
            cases = [dict(r) for r in con.execute('SELECT * FROM illustration_cases')]
            modes = [dict(r) for r in con.execute('SELECT * FROM illustration_modes')]
            self.assertEqual(con.execute('PRAGMA integrity_check').fetchone()[0], 'ok')
            self.assertEqual(con.execute('PRAGMA foreign_key_check').fetchall(), [])
        self.assertEqual(len(rows), 628)
        self.assertEqual(len(cases), 8)
        self.assertEqual(len(modes), 8)
        for row in rows:
            self.assertEqual(row['idr'], values[row['model_id'],row['storey'],row['direction']])
            self.assertEqual(row['elevation_m'], elevations[row['model_id'],row['storey']])
        for case in cases:
            mid=case['model_id']
            expected={(i,d) for i in range(1,models[mid]['storeys']+1) for d in ('X','Y')}
            self.assertEqual({(r['storey'],r['direction']) for r in rows if r['model_id']==mid}, expected)
        for mode in modes:
            self.assertEqual(mode['mode_role'], 'translation_1')
            for period, factor in [('reference_spectrum_period_s','period_reduction_factor'),
                                  ('response_spectrum_period_s','response_period_reduction_factor')]:
                self.assertAlmostEqual(mode[period]/mode['period_s'], mode[factor])

    def test_formula_matches_every_published_spectrum_point(self):
        db = Database(ROOT/'data/buildings.sqlite3')
        for row in db.read('spectra'):
            value = db.spectral_acceleration(row['model_id'], row['period_s'])
            self.assertAlmostEqual(value, row['sa_m_s2'], delta=1e-12)


if __name__ == '__main__':
    unittest.main()
