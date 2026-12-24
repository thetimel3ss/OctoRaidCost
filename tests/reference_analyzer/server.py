#!/usr/bin/env python3
"""Run with python3 server.py; serves only on loopback."""
import json
import os
import re
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from chronicle import decode, summarize
from price_files import latest_prices
from lua_catalog import load_catalog, load_recipes, load_item_names
ROOT = Path(__file__).resolve().parents[2] / 'analyzer'
CUSTOM_DATA = Path(os.environ.get('ORC_CUSTOM_DATA', str(ROOT.parent / 'CustomData')))
BASE = 'https://octo.chronicleclassic.com/api/external/v1/raidlogs/instances/'

def fetch(path):
    request = urllib.request.Request(BASE + path, headers={'User-Agent': 'OctoRaidCost/0.4.0'})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(80 * 1024 * 1024 + 1)
    if len(data) > 80 * 1024 * 1024: raise ValueError('Chronicle response is too large')
    return data

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        try:
            if parsed.path == '/api/raid':
                slug = parse_qs(parsed.query).get('slug', [''])[0]
                if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', slug): raise ValueError('Invalid raid slug')
                instance = json.loads(fetch(slug))
                result = summarize(instance, decode(fetch(slug + '/events/consume')))
                self.reply(json.dumps(result).encode(), 'application/json')
            elif parsed.path == '/api/prices/latest':
                realm = parse_qs(parsed.query).get('realm', [''])[0]
                try:
                    data = latest_prices(CUSTOM_DATA, realm)
                    self.reply(json.dumps(data).encode(), 'application/json')
                except FileNotFoundError as exc:
                    self.reply(json.dumps({'error':str(exc)}).encode(), 'application/json', 404)
            elif parsed.path == '/api/health':
                self.reply(b'{"app":"OctoRaidCost","version":"0.4.0"}', 'application/json')
            elif parsed.path == '/api/catalog':
                data = {'items':load_catalog(),
                        'itemNames':load_item_names(),
                        'recipes':load_recipes()}
                self.reply(json.dumps(data).encode(), 'application/json')
            elif parsed.path in ('/', '/index.html', '/app.js', '/style.css', '/model.js', '/price-data.js', '/report-store.js'):
                name = 'index.html' if parsed.path == '/' else parsed.path[1:]
                types = {'html':'text/html', 'js':'text/javascript', 'css':'text/css'}
                self.reply((ROOT / name).read_bytes(), types[name.split('.')[-1]])
            else: self.send_error(404)
        except (ValueError, OSError, urllib.error.URLError) as exc:
            self.reply(json.dumps({'error':str(exc)}).encode(), 'application/json', 502)
    def reply(self, data, content_type, status=200):
        self.send_response(status); self.send_header('Content-Type', content_type + '; charset=utf-8')
        self.send_header('X-Content-Type-Options', 'nosniff'); self.send_header('Content-Length', str(len(data)))
        self.end_headers(); self.wfile.write(data)

if __name__ == '__main__':
    print('OctoRaidCost: http://127.0.0.1:8765 (Ctrl+C to stop)')
    ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
