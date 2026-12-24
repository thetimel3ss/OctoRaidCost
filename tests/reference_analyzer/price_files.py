"""Discover only OctoRaidCost price exports beside Chronicle's CustomData logs."""
import json
from pathlib import Path
MAX_BYTES=10*1024*1024

def latest_prices(directory, realm=''):
    directory=Path(directory)
    if not directory.is_dir():
        raise FileNotFoundError('CustomData folder not found. Complete a scan or click Export TXT in game with Nampower enabled.')
    candidates=sorted((p for p in directory.glob('OctoRaidCost_*.txt') if p.is_file() and not p.is_symlink()),key=lambda p:p.stat().st_mtime,reverse=True)
    for path in candidates:
        try:
            if path.stat().st_size>MAX_BYTES:continue
            payload=json.loads(path.read_text(encoding='utf-8-sig'))
            if not isinstance(payload,dict) or payload.get('format')!='OctoRaidCostPrices' or payload.get('version')!=1:continue
            collections=[payload.get(k,{}) for k in ('realms','lastComplete','auxPrices')]
            if any(not isinstance(c,dict) for c in collections):continue
            if payload.get('reset') is True and (not isinstance(payload.get('realm'),str) or not payload['realm'] or any(collections)):continue
            if realm and not any(realm in c for c in collections) and not (payload.get('reset') is True and payload.get('realm') == realm):continue
            return {'filename':path.name,'data':payload}
        except (OSError,ValueError):continue
    raise FileNotFoundError('No matching OctoRaidCost TXT export found. Complete a scan or click Export TXT in game. You can also select a TXT file manually.')
