"""Read the illustration views from the published SQLite database."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import json
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from seismic_database import Database

def selection():
    return json.loads((ROOT/'examples/data/illustrations.json').read_text('utf8'))['model_ids']

def load_cases():
    db=Database(ROOT/'data/buildings.sqlite3')
    cases={r['model_id']:r for r in db.read('analysis_cases')}
    return [cases[mid] for mid in selection()]

def load_profiles():
    path=ROOT/'data/buildings.sqlite3'
    with closing(sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)) as con:
        con.row_factory=sqlite3.Row
        return [dict(r) for r in con.execute('SELECT * FROM illustration_profiles ORDER BY model_id, storey, direction')]

if __name__ == '__main__':
    profiles=load_profiles()
    print('Storey-direction records:', len(profiles))
    print('Records per building:', dict(Counter(row['model_id'] for row in profiles)))
    print('First record:', profiles[0])
