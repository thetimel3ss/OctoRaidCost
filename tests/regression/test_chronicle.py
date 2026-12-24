import gzip
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tests'/'reference_analyzer'))
from chronicle import decode, summarize

def vint(n):
 b=bytearray()
 while n>127:b.append((n&127)|128);n>>=7
 b.append(n);return bytes(b)
def blob(n,b):return vint(n*8+2)+vint(len(b))+b
def event(**changes):
 d=dict(encounter='a',consume='use1',evidence='e1',player='p',item=13457,candidates=[],name='Greater Fire Protection Potion',spell='',kind=1,confidence=1,consumed=100,observed=100)
 d.update(changes);return d
class Tests(unittest.TestCase):
 def test_projection_and_multi_evidence_count_once(self):
  es=[event(),event(encounter='b'),event(evidence='e2',kind=7,consumed=0)]
  r=summarize({'players':{'p':{'name':'Player'}}},es)
  self.assertEqual(len(r['rows']),1);self.assertEqual(r['rows'][0]['quantity'],1)
  self.assertEqual(r['rows'][0]['status'],'observed')
 def test_active_ambiguous_conflicting_and_non_roster(self):
  es=[event(consume='active',kind=7,consumed=0),event(consume='unknown',evidence='e2',item=0,candidates=[1,2]),event(player='pet',evidence='e3')]
  r=summarize({'players':{'p':{}}},es)
  self.assertEqual({x['status'] for x in r['rows']},{'active','ambiguous'})
  r=summarize({'players':{'p':{}}},[event(),event(evidence='other',item=42)])
  self.assertEqual(r['rows'][0]['status'],'ambiguous')
 def test_candidate_identity_does_not_become_confirmed_spending(self):
  es=[event(item=0,candidates=[13457],spell='Fire Protection',name='',kind=2)]
  r=summarize({'players':{'p':{}}},es)
  self.assertEqual(r['rows'][0]['status'],'inferred')
  self.assertEqual(r['rows'][0]['item'],13457)
  self.assertEqual(r['rows'][0]['name'],'Greater Fire Protection Potion')
  es[0]['kind']=7;es[0]['consumed']=0
  self.assertEqual(summarize({'players':{'p':{}}},es)['rows'][0]['status'],'active')
 def test_food_ticks_stay_separate_and_multi_candidate_is_not_guessed(self):
  es=[event(item=0,candidates=[20388,20389],spell='Food',name='',kind=9),
      event(consume='other',evidence='other',item=0,candidates=[13444,23578],spell='Restore Mana',name='')]
  rows=summarize({'players':{'p':{}}},es)['rows']
  self.assertEqual({r['status'] for r in rows},{'recovery','ambiguous'})
  self.assertEqual(next(r for r in rows if r['status']=='ambiguous')['item'],0)
 def test_conflicting_candidate_sets_remain_ambiguous(self):
  es=[event(item=0,candidates=[13444],name=''),event(evidence='e2',item=0,candidates=[23578],name='')]
  self.assertEqual(summarize({'players':{'p':{}}},es)['rows'][0]['status'],'ambiguous')
 def test_cast_eligibility_correlation_and_repeated_uses(self):
  es=[event(consume='direct',evidence='direct',consumed=100),
      event(consume='cast',evidence='cast',item=0,candidates=[13457],name='',spell='Fire Protection',kind=2,consumed=100),
      event(consume='later',evidence='later',consumed=200),
      event(consume='castlater',evidence='castlater',item=0,candidates=[13457],name='',kind=2,consumed=300),
      event(consume='aura',evidence='aura',item=0,candidates=[13457],name='',kind=3,consumed=400)]
  r=summarize({'players':{'p':{}}},es)
  self.assertEqual(r['diagnostics']['correlated'],1)
  self.assertEqual(sum(x['quantity'] for x in r['rows'] if x['status']=='observed'),2)
  self.assertEqual(sum(x['eligible'] for x in r['ledger']),1)
  self.assertEqual(len(r['ledger']),4)
 def test_assignment_uses_consumption_time_not_projection(self):
  instance={'players':{'p':{}},'encounters':[
   {'id':'a','start_time':'2026-01-01T00:00:00Z','end_time':'2026-01-01T00:01:00Z','boss':False},
   {'id':'b','start_time':'2026-01-01T00:02:00Z','end_time':'2026-01-01T00:03:00Z','boss':True}]}
  timestamp=1767225630000
  r=summarize(instance,[event(encounter='b',consumed=timestamp)])
  self.assertEqual(r['ledger'][0]['encounter'],'a')
 def test_real_alegria_two_out_of_combat_uses_each(self):
  fixture=json.loads((Path(__file__).parent/'fixtures/alegria-precombat.json').read_text())
  r=summarize({'players':{fixture['player']:{'name':'Alegria'}}},fixture['events'])
  for item in [8423,61224,20007]:
   uses=[e for e in r['ledger'] if e['item']==item]
   self.assertEqual(len(uses),2)
   self.assertTrue(all(e['eligible'] and e['status']=='inferred' and e['itemSource']=='effect' for e in uses))
 def test_active_snapshot_cannot_promote_effect_to_direct(self):
  es=[event(item=0,candidates=[20007],kind=9,confidence=2,name='',spell='Mana Regeneration'),
      event(evidence='active',item=20007,candidates=[],kind=7,confidence=2,consumed=0)]
  row=summarize({'players':{'p':{}}},es)['ledger'][0]
  self.assertEqual(row['status'],'inferred');self.assertTrue(row['eligible'])
  self.assertEqual(row['effectName'],'Mana Regeneration')
 def test_precombat_generic_food_is_not_charged(self):
  es=[event(item=0,candidates=[13931],kind=9,confidence=2,name='',spell='Food'),
      event(evidence='active',item=13931,kind=7,confidence=2,consumed=0)]
  row=summarize({'players':{'p':{}}},es)['ledger'][0]
  self.assertEqual(row['status'],'recovery');self.assertFalse(row['eligible'])
 def test_candidate_names_are_items_not_spell_aliases(self):
  row=summarize({'players':{'p':{}}},[event(item=0,candidates=[13444,23578],name='',spell='Restore Mana',confidence=3)])['ledger'][0]
  self.assertEqual([e['name'] for e in row['candidateDetails']],['Major Mana Potion','Diet McWeaksauce'])
 def test_wire_and_boundaries(self):
  msg=blob(2,b'use')+blob(3,b'evidence')+blob(4,b'p')+vint(5*8)+vint(13457)
  body=vint(len(msg))+msg
  frame=vint(1)+b'a'+vint(100)+vint(1)+vint(len(body))+body
  decoded=decode(gzip.compress(frame));self.assertEqual(decoded[0]['item'],13457)
  with self.assertRaises(ValueError):decode(gzip.compress(frame[:-1]))
  with self.assertRaises(ValueError):decode(gzip.compress(frame+b'\x80'))
if __name__=='__main__':unittest.main()
