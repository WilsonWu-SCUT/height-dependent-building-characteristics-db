import json
from pathlib import Path
import unittest
from seismic_database import Database

ROOT = Path(__file__).resolve().parents[1]


class BrowserDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = Database(ROOT/'data')
        cls.properties = {r['model_id']:r for r in cls.db.read('building_properties')}
        cls.materials = {r['model_id']:r for r in cls.db.read('materials_building')}
        cls.floors = {}
        for r in cls.db.read('floors'):
            cls.floors.setdefault(r['model_id'],[]).append(r)
        cls.floor_materials = {}
        for r in cls.db.read('materials_floor'):
            cls.floor_materials.setdefault(r['model_id'],[]).append(r)
        cls.cases = {r['model_id']:r for r in cls.db.read('analysis_cases')}
        cls.modes = {}
        for r in cls.db.read('modes'):
            cls.modes.setdefault(r['model_id'], []).append(r)
        cls.responses = {(r['model_id'],r['storey'],r['direction'],r['quantity']):r['value']
                         for r in cls.db.read('responses')}
        cls.spectra = {}
        for r in cls.db.read('spectra'):
            cls.spectra.setdefault(r['model_id'],[]).append([r['period_s'],r['sa_m_s2']])

    def test_all_browser_models_match_sqlite_records(self):
        catalog = json.loads((ROOT/'web/data/catalog.json').read_text('utf8'))
        self.assertEqual({r['model_id'] for r in catalog['models']},set(self.materials))
        self.assertEqual(len(catalog['models']),600)
        for entry in catalog['models']:
            mid = entry['model_id']
            bundle = json.loads((ROOT/'web/data/models'/(mid+'.json')).read_text('utf8'))
            self.assertEqual(bundle['properties'],self.properties[mid])
            self.assertEqual(bundle['floors'],self.floors[mid])
            self.assertEqual(bundle['materials'],self.materials[mid])
            self.assertEqual(bundle['analysis_case'],self.cases[mid])
            self.assertEqual(bundle['spectrum'],self.spectra[mid])
            self.assertEqual(bundle['materials_floor'],self.floor_materials[mid])
            self.assertEqual(len(bundle['materials_floor']),entry['storeys'])
            self.assertEqual(bundle['modes'],self.modes[mid])
            self.assertEqual(len(bundle['modes']),5)
            self.assertEqual({r['storey'] for r in bundle['responses']},set(range(1,entry['storeys']+1)))
            for r in bundle['responses']:
                for direction in ('X','Y'):
                    for quantity in ('idr','acceleration'):
                        self.assertEqual(r[quantity+'_'+direction.lower()],
                                         self.responses[mid,r['storey'],direction,quantity])
            self.assertTrue((ROOT/'data/images'/(mid+'.png')).is_file())

    def test_published_response_context_is_elastic_dbe(self):
        manifest = json.loads((ROOT/'data/manifest.json').read_text('utf8'))
        catalog = json.loads((ROOT/'web/data/catalog.json').read_text('utf8'))
        context = manifest['response_context']
        self.assertEqual(context['earthquake_level'],'DBE')
        self.assertEqual(context['response_type'],'elastic')
        self.assertEqual(context['analysis_method'],'response_spectrum')
        self.assertEqual(catalog['response_context'],context)
        self.assertEqual({r['level'] for r in self.cases.values()},{'design_basis'})
        for mid in self.materials:
            bundle = json.loads((ROOT/'web/data/models'/(mid+'.json')).read_text('utf8'))
            self.assertEqual(bundle['response_context'],context)

    def test_residential_steel_class_uses_combined_steel_mass(self):
        residential = {m['model_id'] for m in self.db.models(occupancy='residential')}
        for mid in residential:
            r = self.materials[mid]
            self.assertEqual(r['steel_composition_class'],'low')
            self.assertAlmostEqual(r['yr_kg_m3'],(r['reinforcement_kg']+r['structural_steel_kg'])/r['concrete_m3'])
            self.assertEqual(r['ys_kg_m2'],0)


if __name__=='__main__':unittest.main()
