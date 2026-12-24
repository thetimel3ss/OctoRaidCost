import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tests'/'reference_analyzer'))
from price_files import latest_prices
class PriceFileTests(unittest.TestCase):
 def test_only_price_exports_and_matching_realm(self):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   (root/'Chronicle_Player.txt').write_text('combat logs must never be parsed as prices')
   (root/'OctoRaidCost_bad.txt').write_text('{broken')
   payload={'format':'OctoRaidCostPrices','version':1,'realms':{'N\'Zoth':{'realm':"N'Zoth",'prices':{}}}}
   (root/'OctoRaidCost_valid.txt').write_text(json.dumps(payload))
   result=latest_prices(root,"N'Zoth")
   self.assertEqual(result['filename'],'OctoRaidCost_valid.txt')
   self.assertEqual(result['data'],payload)
   with self.assertRaises(FileNotFoundError):latest_prices(root,'Other realm')
 def test_missing_folder_and_unrelated_files(self):
  with tempfile.TemporaryDirectory() as directory:
   with self.assertRaises(FileNotFoundError):latest_prices(Path(directory)/'missing')
   with self.assertRaises(FileNotFoundError):latest_prices(directory)

 def test_reset_header_prevents_old_price_fallback(self):
  import os
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory)
   old=root/'OctoRaidCost_old.txt'
   old.write_text(json.dumps({'format':'OctoRaidCostPrices','version':1,'realms':{'N':{'realm':'N','prices':{'1':{'copper':500}}}}}))
   os.utime(old,(1000,1000))
   cleared={'format':'OctoRaidCostPrices','version':1,'realm':'N','reset':True,'realms':{},'lastComplete':{},'auxPrices':{}}
   (root/'OctoRaidCost_N.txt').write_text(json.dumps(cleared))
   result=latest_prices(root,'N')
   self.assertTrue(result['data']['reset'])
   self.assertEqual(result['filename'],'OctoRaidCost_N.txt')
   with self.assertRaises(FileNotFoundError):latest_prices(root,'Other')
