import io
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock,patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tests'/'reference_analyzer'))
import start
class LauncherTests(unittest.TestCase):
 def test_linux_requests_one_open_with_no_fallback(self):
  with patch.object(start.sys,'platform','linux'),patch.object(start.shutil,'which',return_value='/usr/bin/xdg-open'),patch.object(start.subprocess,'Popen') as opened:
   self.assertTrue(start.open_browser(start.URL))
   opened.assert_called_once_with(['/usr/bin/xdg-open',start.URL],stdout=start.subprocess.DEVNULL,stderr=start.subprocess.DEVNULL)
 def test_open_failure_does_not_launch_another_handler(self):
  with patch.object(start.sys,'platform','linux'),patch.object(start.shutil,'which',return_value='/usr/bin/xdg-open'),patch.object(start.subprocess,'Popen',side_effect=OSError('failed')) as opened:
   self.assertFalse(start.open_browser(start.URL));opened.assert_called_once()
 def test_running_server_never_reopens_browser(self):
  response=io.BytesIO(b'{"app":"OctoRaidCost"}')
  with patch.object(start,'ThreadingHTTPServer',side_effect=OSError('in use')),patch.object(start.urllib.request,'urlopen',return_value=response),patch.object(start,'open_browser') as opened,patch('builtins.print'):
   start.main();opened.assert_not_called()
 def test_new_server_opens_once_and_shuts_down(self):
  server=Mock()
  with patch.object(start,'ThreadingHTTPServer',return_value=server),patch.object(start.threading,'Thread'),patch.object(start.threading,'Event') as event,patch.object(start,'open_browser',return_value=True) as opened,patch('builtins.print'):
   event.return_value.wait.side_effect=KeyboardInterrupt
   start.main();opened.assert_called_once_with(start.URL);server.shutdown.assert_called_once();server.server_close.assert_called_once()
