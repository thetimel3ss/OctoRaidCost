"""Optional Lua runtime simulation via the system shared library."""
import ctypes
import ctypes.util
import json
import unittest
from pathlib import Path
class ScannerTest(unittest.TestCase):
 def test_scanner(self):
  library=ctypes.util.find_library('lua5.4')
  if not library:self.skipTest('System Lua 5.4 library unavailable')
  lua=ctypes.CDLL(library)
  lua.luaL_newstate.restype=ctypes.c_void_p
  lua.luaL_openlibs.argtypes=[ctypes.c_void_p]
  lua.luaL_loadfilex.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p]
  lua.lua_pcallk.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_longlong,ctypes.c_void_p]
  lua.lua_tolstring.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];lua.lua_tolstring.restype=ctypes.c_char_p
  lua.lua_getglobal.argtypes=[ctypes.c_void_p,ctypes.c_char_p]
  lua.lua_close.argtypes=[ctypes.c_void_p]
  state=lua.luaL_newstate();lua.luaL_openlibs(state)
  try:
   code=lua.luaL_loadfilex(state,str(Path(__file__).with_name('scanner.lua')).encode(),None)
   if not code:code=lua.lua_pcallk(state,0,0,0,0,None)
   self.assertEqual(code,0,(lua.lua_tolstring(state,-1,None) or b'').decode())
   lua.lua_getglobal(state,b'ORCTestExport')
   exported=json.loads(lua.lua_tolstring(state,-1,None).decode())
   self.assertEqual(exported['format'],'OctoRaidCostPrices')
   self.assertEqual(exported['character'],'Player "One"')
   self.assertEqual(exported['realm'],'Test Realm')
   self.assertRegex(exported['date'],r'^\d{4}-\d{2}-\d{2}$')
   self.assertRegex(exported['time'],r'^\d{2}:\d{2}:\d{2}$')
   current=exported['realms']['Test Realm']
   self.assertNotIn('ids',current)
   self.assertNotIn('name',exported['lastComplete']['Test Realm']['prices']['13457'])
   self.assertNotIn('samples',exported['lastComplete']['Test Realm']['prices']['13457'])
   self.assertIn('Test Realm',exported['realms'])
   self.assertEqual(exported['auxPrices']['Test Realm']['prices']['13457']['historicalCopper'],25000)
   lua.lua_getglobal(state,b'ORCTestResetExport')
   cleared=json.loads(lua.lua_tolstring(state,-1,None).decode())
   self.assertIs(cleared['reset'],True)
   self.assertEqual(cleared['realm'],'Test Realm')
   for key in ['realms','lastComplete','auxPrices']:self.assertEqual(cleared[key],{})
  finally:lua.lua_close(state)
