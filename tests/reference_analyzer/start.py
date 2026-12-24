#!/usr/bin/env python3
"""Start the loopback analyzer and request one browser opening per server."""
import json
import os
import shutil
import subprocess
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from server import Handler
URL='http://127.0.0.1:8765'

def open_browser(url):
    """Use one OS handler, without browser-controller fallbacks that can reopen it."""
    try:
        if sys.platform == 'win32':
            os.startfile(url)
        else:
            program = 'open' if sys.platform == 'darwin' else 'xdg-open'
            executable = shutil.which(program)
            if not executable:
                return False
            subprocess.Popen([executable,url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        return True
    except OSError:
        return False

def main():
    try:
        server=ThreadingHTTPServer(('127.0.0.1',8765),Handler)
    except OSError as exc:
        try:
            with urllib.request.urlopen(URL+'/api/health',timeout=2) as response:
                existing=json.load(response)
            if existing.get('app')!='OctoRaidCost':
                raise ValueError('Another app is using port 8765')
        except Exception:
            raise SystemExit('Cannot start OctoRaidCost: '+str(exc)+'. Close the program using port 8765 and retry.')
        print('OctoRaidCost is already running at '+URL+'\nUse the existing browser tab; no additional tab was opened.')
        return
    threading.Thread(target=server.serve_forever,daemon=True).start()
    if not open_browser(URL):
        print('Open this address in your browser: '+URL)
    print('OctoRaidCost is running at '+URL+'\nKeep this window open. Press Ctrl+C to stop.')
    try:
        threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()

if __name__=='__main__':
    main()
