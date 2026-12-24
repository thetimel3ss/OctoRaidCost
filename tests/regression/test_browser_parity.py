"""Compare the published JS data reader and evidence classifier to the legacy baseline."""
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests' / 'reference_analyzer'))
from chronicle import summarize
from lua_catalog import load_catalog, load_recipes, load_item_names
from test_chronicle import event


class BrowserParityTests(unittest.TestCase):
    def test_catalog_and_classification_parity(self):
        if not shutil.which('node'):
            self.skipTest('Node is needed for browser parity checks')
        instance = {'players': {'p': {'name': 'Player'}}, 'encounters': []}
        cases = [
            [event()],
            [event(), event(encounter='b'), event(evidence='e2', kind=7, consumed=0)],
            [event(item=0, candidates=[13457], kind=9, confidence=2)],
            [event(item=0, candidates=[13457], kind=3, confidence=2)],
            [event(item=0, candidates=[1, 2])],
            [event(kind=7, consumed=0)],
            [event(item=0, candidates=[13457], spell='Food', kind=9)],
            [event(), event(consume='cast', evidence='cast', item=0, candidates=[13457], kind=2)],
            [event(), event(consume='later', evidence='later', consumed=200)],
            [event(), event(evidence='other', item=42)],
        ]
        fixture = json.loads((Path(__file__).parent / 'fixtures' / 'alegria-precombat.json').read_text())
        pairs = [(instance, events) for events in cases]
        pairs.append(({'players': {fixture['player']: {'name': 'Alegria'}}}, fixture['events']))
        payload = {'catalog': {'items': load_catalog(), 'recipes': load_recipes(), 'itemNames': load_item_names()},
                   'cases': [{'instance': i, 'events': e, 'expected': summarize(i, e)} for i, e in pairs]}
        script = """
const fs=require('node:fs'),assert=require('node:assert/strict');
const shared=require('./analyzer/shared-data.js'),chronicle=require('./analyzer/chronicle.js');
let input='';process.stdin.on('data',d=>input+=d);process.stdin.on('end',()=>{
 const data=JSON.parse(input),catalog=shared.catalog(...['Catalog.lua','Recipes.lua','ItemNames.lua'].map(n=>fs.readFileSync(n,'utf8')));
 assert.deepEqual(JSON.parse(JSON.stringify(catalog)),data.catalog);
 for(const c of data.cases)assert.deepEqual(chronicle.summarize(c.instance,c.events,catalog.items,catalog.itemNames),{...c.expected,analysisVersion:3});
});
"""
        result = subprocess.run(['node', '-e', script], input=json.dumps(payload), text=True, capture_output=True, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
