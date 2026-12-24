"""Real Firefox test of static hosting, Chronicle CORS, price imports and reports."""
import base64
import json
import os
import shutil
import tempfile
from pathlib import Path
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
children = []
session = None
price_file = os.environ.get('ORC_TEST_PRICE_FILE')
if not price_file or not Path(price_file).is_file():
    raise SystemExit('Set ORC_TEST_PRICE_FILE to an existing ORC price TXT for this optional live-raid test.')
if os.environ.get('ORC_EXPECT_OLD_PRICES') and not os.environ.get('ORC_FRESH_PRICE_FILE'):
    raise SystemExit('ORC_EXPECT_OLD_PRICES also requires ORC_FRESH_PRICE_FILE.')
geckodriver = os.environ.get('GECKODRIVER') or shutil.which('geckodriver')
firefox = os.environ.get('FIREFOX_BINARY') or shutil.which('firefox')
if not geckodriver or not firefox:
    raise SystemExit('Install Firefox and geckodriver, or set FIREFOX_BINARY and GECKODRIVER.')
artifacts = Path(os.environ.get('ORC_TEST_ARTIFACTS', str(ROOT / 'tests' / 'artifacts')))
artifacts.mkdir(parents=True, exist_ok=True)
try:
    url = os.environ.get('ORC_TEST_URL', 'http://127.0.0.1:8771/').rstrip('/') + '/'
    if url.startswith('http://127.'):
        children.append(subprocess.Popen([sys.executable, '-m', 'http.server', '8771', '--bind', '127.0.0.1', '--directory', str(ROOT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    children.append(subprocess.Popen([geckodriver, '--port', '4452', '--host', '127.0.0.1', '--profile-root', tempfile.gettempdir()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))

    def request(url, data=None, method=None):
        req = urllib.request.Request(url, None if data is None else json.dumps(data).encode(), {'Content-Type': 'application/json'}, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5 if method == 'DELETE' else 100) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            raise RuntimeError(error.read().decode()) from error

    for _ in range(100):
        try:
            request('http://127.0.0.1:4452/status')
            break
        except Exception:
            time.sleep(.1)
    session = request('http://127.0.0.1:4452/session', {'capabilities': {'alwaysMatch': {'browserName': 'firefox', 'moz:firefoxOptions': {'binary': firefox, 'args': ['-headless']}}}})['value']['sessionId']
    base = 'http://127.0.0.1:4452/session/' + session

    def call(path, data=None):
        return request(base + path, data)['value']

    def js(script):
        return call('/execute/sync', {'script': script, 'args': []})

    def async_js(script):
        return call('/execute/async', {'script': script, 'args': []})

    call('/timeouts', {'script': 95000, 'pageLoad': 95000})
    call('/window/rect', {'width': 1440, 'height': 1100})
    call('/url', {'url': url + 'analyzer/'})
    favicons = async_js("const done=arguments[arguments.length-1];Promise.all([...document.querySelectorAll('link[rel=icon]')].map(link=>new Promise(resolve=>{const image=new Image();image.onload=()=>resolve(image.naturalWidth>0);image.onerror=()=>resolve(false);image.src=link.href}))).then(done)")
    assert len(favicons)==2 and all(favicons), favicons
    status = async_js("const done=arguments[arguments.length-1];document.getElementById('raid').value='MP_wDoTigZRrLJb0';document.getElementById('load').onclick().then(()=>done(document.getElementById('message').textContent));")
    assert 'Raid loaded' in status, status
    print('Chronicle downloaded and analyzed in Firefox', flush=True)
    row = call('/element', {'using': 'css selector', 'value': '#chart button.rank-row'})['element-6066-11e4-a52e-4f735466cecf']
    background = js("return getComputedStyle(document.querySelector('#chart .rank-row')).backgroundColor")
    call('/actions', {'actions': [{'type': 'pointer', 'id': 'mouse', 'parameters': {'pointerType': 'mouse'}, 'actions': [{'type': 'pointerMove', 'duration': 100, 'origin': {'element-6066-11e4-a52e-4f735466cecf': row}, 'x': 0, 'y': 0}]}]})
    time.sleep(.3)
    assert js("return getComputedStyle(document.querySelector('#chart .rank-row')).cursor") == 'pointer'
    assert js("return getComputedStyle(document.querySelector('#chart .rank-row')).backgroundColor") != background
    assert js("return document.querySelector('#chart .rank-row button')===null")
    for selector in ['#chart [data-player-report]','#totals [data-player-report]']:
        navigation = js("document.querySelector('[data-view=overview]').click();const details=document.querySelector('.full-breakdown');if(details)details.open=true;const b=document.querySelector('"+selector+"');const id=b.dataset.playerReport;const target=b.querySelector('.rank-track')||b;target.click();return {id,selected:document.getElementById('playerDetail').value,visible:!document.querySelector('[data-panel=players]').hidden,report:document.getElementById('pivot').textContent.includes((b.querySelector('.player-report-name')||b).textContent)}")
        assert navigation['id']==navigation['selected'] and navigation['visible'] and navigation['report'], navigation
    navigation = js("document.querySelector('[data-view=overview]').click();const orientation=document.getElementById('orientation');orientation.value='vertical';orientation.dispatchEvent(new Event('change'));const b=document.querySelector('#chart [data-player-report]');const id=b.dataset.playerReport;const target=b.querySelector('.rank-track')||b;target.click();return {id,selected:document.getElementById('playerDetail').value,visible:!document.querySelector('[data-panel=players]').hidden}")
    assert navigation['id']==navigation['selected'] and navigation['visible'], navigation
    js("const orientation=document.getElementById('orientation');orientation.value='horizontal';orientation.dispatchEvent(new Event('change'))")
    print('Overview player links passed in horizontal, vertical and full-breakdown views', flush=True)
    for view in ['players','prices','evidence','history','overview']:
        assert js("document.querySelector('[data-view=\""+view+"\"]').click();return !document.querySelector('[data-panel=\""+view+"\"]').hidden")
    assert js("return !document.getElementById('referenceRaid') && !location.search.includes('sample')")
    assert js("return document.querySelector('.workspace-footer a').href.includes('chronicleclassic.com')")
    element = call('/element' , {'using': 'css selector', 'value': '#prices'})['element-6066-11e4-a52e-4f735466cecf']
    call('/element/' + element + '/value', {'text': price_file})
    status = async_js("const done=arguments[arguments.length-1];let n=0;const wait=()=>{if(document.getElementById('message').textContent.includes('Price export loaded')||n++>100)done(document.getElementById('message').textContent);else setTimeout(wait,100)};wait();")
    assert 'Price export loaded' in status, status
    if os.environ.get('ORC_EXPECT_SMART_INGREDIENTS'):
        assert js("return document.getElementById('priceInfo').textContent.includes('Smart scan') && document.getElementById('priceInfo').textContent.includes('Ingredients phase')")
    if os.environ.get('ORC_EXPECT_OLD_PRICES'):
        assert js("return !document.getElementById('priceAgeWarning').hidden && document.getElementById('priceAgeDetails').textContent.includes('Run a new Auction House scan') && document.querySelectorAll('#priceAgeWarning button').length===0")
        value_with_old_prices = js("return document.getElementById('metricValue').textContent")
        assert js("return document.querySelectorAll('#chart [data-player-report]').length") == 34
        (artifacts / 'orc-stale-price-banner.png').write_bytes(base64.b64decode(call('/screenshot')))
        js("document.getElementById('message').textContent='Loading recent scan…'")
        fresh = os.environ['ORC_FRESH_PRICE_FILE']
        call('/element/' + element + '/value', {'text': fresh})
        status = async_js("const done=arguments[arguments.length-1];let n=0;const wait=()=>{if(document.getElementById('message').textContent.includes('Price export loaded')||n++>100)done(document.getElementById('message').textContent);else setTimeout(wait,100)};wait()")
        assert 'Price export loaded' in status
        assert js("return document.getElementById('priceAgeWarning').hidden")
        assert js("return document.getElementById('metricValue').textContent") == value_with_old_prices
        print('Favicon resources, passive three-day warning, continued old-price analysis and fresh-scan dismissal passed', flush=True)
    assert js("return document.getElementById('playerDetail').options.length") == 34
    js("const sel=document.getElementById('playerDetail');sel.value=Array.from(sel.options).find(o=>o.text==='Alegria').value;sel.dispatchEvent(new Event('change'))")
    counts = js("return Array.from(document.querySelectorAll('#pivot table:first-of-type tbody tr')).filter(r=>/Cerebral Cortex Compound|Dreamshard Elixir|Mageblood Potion/.test(r.cells[0].textContent)).map(r=>[r.cells[0].textContent,r.cells[1].textContent]);")
    assert len(counts) == 3 and all(row[1] == '2' for row in counts), counts
    assert js("return document.getElementById('txtPlayer')!==null&&document.getElementById('txtAllPlayers')!==null&&document.getElementById('latestPrices')===null")
    report = async_js("const done=arguments[arguments.length-1],oldURL=URL.createObjectURL,oldClick=HTMLAnchorElement.prototype.click;URL.createObjectURL=blob=>{blob.text().then(done);return 'blob:test';};HTMLAnchorElement.prototype.click=function(){};document.getElementById('txtPlayer').click();URL.createObjectURL=oldURL;HTMLAnchorElement.prototype.click=oldClick;")
    assert 'Cerebral Cortex Compound' in report and 'REPLACEMENT VALUE' in report and 'Direct item cost' in report
    report = async_js("const done=arguments[arguments.length-1],oldURL=URL.createObjectURL,oldClick=HTMLAnchorElement.prototype.click;URL.createObjectURL=blob=>{blob.text().then(done);return 'blob:test';};HTMLAnchorElement.prototype.click=function(){};document.getElementById('txtAllPlayers').click();URL.createObjectURL=oldURL;HTMLAnchorElement.prototype.click=oldClick;")
    assert 'Alegria' in report and 'Darktree' in report
    assert js("return [...document.querySelectorAll('#pivot img')].every(i=>i.complete&&i.naturalWidth>0) && document.querySelectorAll('#pivot .consumable-icon').length>0")
    assert js("return getComputedStyle(document.querySelector('#pivot .class-icon')).borderRadius==='50%'")
    js("document.querySelector('[data-view=players]').click()")
    layout = js("const r=id=>{const b=document.getElementById(id).getBoundingClientRect();return {left:b.left,right:b.right,top:b.top,bottom:b.bottom}};return {pdf:r('printPlayer'),txt:r('txtPlayer'),allPdf:r('printAllPlayers'),allTxt:r('txtAllPlayers'),player:r('playerDetail'),layout:r('pdfLayout'),value:document.getElementById('pdfLayout').value}")
    assert layout['value'] == 'cards', layout
    assert abs(layout['pdf']['top']-layout['txt']['top'])<1 and layout['pdf']['right']<=layout['txt']['left'], layout
    assert layout['allPdf']['top']>max(layout['player']['bottom'],layout['layout']['bottom']) and abs(layout['allPdf']['top']-layout['allTxt']['top'])<1, layout
    assert not js("return document.getElementById('includeActive').checked")
    initial_value = js("return Number(document.getElementById('metricValue').textContent.replace(/[^0-9.]/g,''))")
    js("const box=document.getElementById('includeActive');box.checked=true;box.dispatchEvent(new Event('change'))")
    assert js("return Number(document.getElementById('metricValue').textContent.replace(/[^0-9.]/g,''))") > initial_value
    active_text = async_js("const done=arguments[arguments.length-1],oldURL=URL.createObjectURL,oldClick=HTMLAnchorElement.prototype.click;URL.createObjectURL=blob=>{blob.text().then(done);return 'blob:test';};HTMLAnchorElement.prototype.click=function(){};document.getElementById('txtAllPlayers').click();URL.createObjectURL=oldURL;HTMLAnchorElement.prototype.click=oldClick;")
    assert ' A1' in active_text and 'initial already-active' in active_text, active_text[:400]
    js("const box=document.getElementById('includeActive');box.checked=false;box.dispatchEvent(new Event('change'))")
    assert js("return Number(document.getElementById('metricValue').textContent.replace(/[^0-9.]/g,''))") == initial_value
    for width in [900,520]:
        call('/window/rect', {'width': width, 'height': 1100})
        assert js("return ['printPlayer','txtPlayer','printAllPlayers','txtAllPlayers'].every(id=>{const b=document.getElementById(id).getBoundingClientRect();return b.left>=0&&b.right<=innerWidth})")
    call('/window/rect', {'width': 1440, 'height': 1100})
    print('Report controls/default cards, active-estimate toggle/TXT and responsive action groups passed', flush=True)
    print('Price import, quantities and TXT downloads passed', flush=True)
    js("window.print=()=>{};document.getElementById('pdfLayout').value='detailed';document.getElementById('printPlayer').click()")
    pdf = call('/print', {'background': True, 'page': {'width': 21, 'height': 29.7}, 'margin': {'top': 1.2, 'bottom': 1.2, 'left': 1.2, 'right': 1.2}, 'shrinkToFit': True})
    (artifacts / 'orc-static-player.pdf').write_bytes(base64.b64decode(pdf))
    (artifacts / 'orc-static-browser.png').write_bytes(base64.b64decode(call('/screenshot')))
    assert js("return document.querySelectorAll('#printReport .player-page').length") == 1
    js("document.getElementById('pdfLayout').value='cards';document.getElementById('printAllPlayers').click()")
    assert js("return document.querySelectorAll('#printReport .player-card').length") >= 34
    cards_pdf = call('/print', {'background': True, 'page': {'width': 21, 'height': 29.7}, 'margin': {'top': 1.6, 'bottom': 1.3, 'left': 1.6, 'right': 1.6}, 'shrinkToFit': False})
    (artifacts / 'orc-static-cards.pdf').write_bytes(base64.b64decode(cards_pdf))
    js("document.getElementById('pdfLayout').value='detailed';document.getElementById('printAllPlayers').click()")
    async_js("const done=arguments[arguments.length-1];Promise.all([...document.querySelectorAll('#printReport img')].map(i=>i.decode().catch(()=>{}))).then(()=>done(true))")
    assert js("return document.querySelectorAll('#printReport .print-cover').length===1 && document.querySelectorAll('#printReport .player-page').length>=34 && [...document.querySelectorAll('#printReport img')].every(i=>i.complete&&i.naturalWidth>0)")
    all_pdf = call('/print', {'background': True, 'page': {'width': 21, 'height': 29.7}, 'margin': {'top': 1.6, 'bottom': 1.3, 'left': 1.6, 'right': 1.6}, 'shrinkToFit': False})
    (artifacts / 'orc-static-all-players.pdf').write_bytes(base64.b64decode(all_pdf))
    stored = async_js("const done=arguments[arguments.length-1],r=indexedDB.open('OctoRaidCostChronicle',1);r.onsuccess=()=>{const db=r.result,tx=db.transaction('payloads','readonly'),q=tx.objectStore('payloads').get('v1:MP_wDoTigZRrLJb0');q.onsuccess=()=>{done(q.result?.storedAt||0);db.close()}};r.onerror=()=>done(0)")
    assert stored > 0, 'Chronicle payload was not persisted'
    js("document.getElementById('load').click()")
    async_js("const done=arguments[arguments.length-1];const wait=()=>{if(!document.getElementById('load').disabled)done(document.getElementById('message').textContent);else setTimeout(wait,100)};wait()")
    repeated = async_js("const done=arguments[arguments.length-1],r=indexedDB.open('OctoRaidCostChronicle',1);r.onsuccess=()=>{const db=r.result,q=db.transaction('payloads','readonly').objectStore('payloads').get('v1:MP_wDoTigZRrLJb0');q.onsuccess=()=>{done(q.result?.storedAt||0);db.close()}};r.onerror=()=>done(0)")
    assert repeated == stored, 'Second raid load replaced the cached payload'
    print('Embedded assets, all-player PDFs and persistent Chronicle cache reuse passed', flush=True)
    print('Browser-only flow passed:', url, '34 players; Alegria 2/2/2 uses; real TXT; both TXT downloads and PDF layouts', flush=True)
finally:
    if session:
        try:
            request('http://127.0.0.1:4452/session/' + session, method='DELETE')
        except Exception:
            pass
    for child in children:
        child.terminate()
    for child in children:
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
