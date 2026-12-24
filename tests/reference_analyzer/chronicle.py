"""Chronicle wire reader. No third-party dependencies."""
import gzip
import json
from pathlib import Path

from lua_catalog import load_catalog, load_item_names
CATALOG = load_catalog()
ITEM_NAMES = load_item_names()
from collections import defaultdict, Counter
from datetime import datetime

def varint(data, pos):
    value = 0
    for shift in range(0, 70, 7):
        if pos >= len(data): raise ValueError('Truncated varint')
        byte = data[pos]; pos += 1
        value |= (byte & 127) << shift
        if byte < 128: return value, pos
    raise ValueError('Invalid varint')

def fields(data):
    pos = 0; result = defaultdict(list)
    while pos < len(data):
        key, pos = varint(data, pos); number, wire = key >> 3, key & 7
        if not number: raise ValueError('Invalid protobuf field')
        if wire == 0: value, pos = varint(data, pos)
        elif wire in (1, 2, 5):
            if wire == 2: length, pos = varint(data, pos)
            else: length = 8 if wire == 1 else 4
            end = pos + length
            if end > len(data): raise ValueError('Truncated protobuf field')
            value = data[pos:end]; pos = end
        else: raise ValueError('Unsupported protobuf wire type')
        result[number].append(value)
    return result

def first(f, key, default=0): return f.get(key, [default])[0]
def string(f, key): return first(f, key, b'').decode('utf-8')

def decode(compressed):
    with gzip.GzipFile(fileobj=__import__('io').BytesIO(compressed)) as stream:
        data = stream.read(256 * 1024 * 1024 + 1)
    if len(data) > 256 * 1024 * 1024: raise ValueError('Decoded event stream is too large')
    pos = 0; events = []
    while pos < len(data):
        length, pos = varint(data, pos); end = pos + length
        if end > len(data): raise ValueError('Truncated encounter')
        encounter = data[pos:end].decode(); pos = end
        timestamp, pos = varint(data, pos)
        count, pos = varint(data, pos); length, pos = varint(data, pos)
        end = pos + length
        if end > len(data): raise ValueError('Truncated frame')
        for _ in range(count):
            length, pos = varint(data, pos); stop = pos + length
            if stop > end: raise ValueError('Message exceeds frame')
            f = fields(data[pos:stop]); pos = stop
            candidates = []
            for value in f.get(6, []):
                if isinstance(value, int): candidates.append(value)
                else:
                    p = 0
                    while p < len(value):
                        item, p = varint(value, p); candidates.append(item)
            spell = fields(first(f, 7, b''))
            events.append(dict(encounter=encounter, consume=string(f, 2), evidence=string(f, 3),
                player=string(f, 4), item=first(f, 5), candidates=candidates,
                name=string(f, 15), spell=string(spell, 2), kind=first(f, 8),
                confidence=first(f, 9), consumed=first(f, 10), observed=first(f, 11),
                spell_id=first(spell, 1)))
        if pos != end: raise ValueError('Frame count mismatch')
    return events

def category(name):
    text = name.lower()
    if 'flask' in text or 'concoction' in text: return 'Flasks'
    if any(x in text for x in ('oil', 'sharpen', 'weightstone', 'poison')): return 'Weapon buffs'
    if any(x in text for x in ('sapper', 'grenade', 'dynamite', 'bomb')): return 'Engineering'
    if 'elixir' in text or 'juju' in text or 'firewater' in text: return 'Elixirs and jujus'
    if 'potion' in text or 'rune' in text or 'tea' in text: return 'Potions and recovery'
    if any(x in text for x in ('food', 'soup', 'delight', 'medley', 'surprise', 'rum', 'merlot', 'drink', 'chili', 'fish', 'squid', 'steak')): return 'Food and drink'
    return 'Other'

def millis(value):
    if not value: return 0
    return int(datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp() * 1000)

def summarize(instance, events):
    groups = defaultdict(list); seen = set()
    players = instance.get('players', {})
    for event in events:
        if not event['consume'] or not event['evidence']: continue
        key = (event['player'], event['evidence'])
        if key in seen: continue
        seen.add(key); groups[(event['player'], event['consume'])].append(event)
    encounters = [dict(id=e['id'], name=e.get('name', 'Encounter'), boss=e.get('boss', False),
                       outcome=e.get('kill_type', 'unknown'), start=millis(e.get('start_time')),
                       end=millis(e.get('end_time'))) for e in instance.get('encounters', [])]
    ledger = []
    for (player, consume), evidence in groups.items():
        if player not in players: continue
        exact = {e['item'] for e in evidence if e['item']}
        chosen = max(evidence, key=lambda e: (bool(e['consumed'] and e['kind'] != 7), bool(e['spell']), bool(e['item']), bool(e['name']), e['confidence'] == 1))
        sets = [set(e['candidates']) for e in evidence if e['candidates']]
        compatible = set.intersection(*sets) if sets else set()
        item = next(iter(exact)) if len(exact) == 1 else 0
        if not exact and len(compatible) == 1: item = next(iter(compatible))
        recorded = any(e['item'] == item and item and e['consumed'] and e['kind'] != 7 and
                       (e['kind'] == 1 or e['confidence'] == 1) for e in evidence)
        derived = bool(item) and not recorded
        timestamps = [e['consumed'] for e in evidence if e['consumed'] and e['kind'] != 7]
        timestamp = min(timestamps) if timestamps else 0
        status = 'inferred' if derived and timestamp else 'observed' if item and timestamp else 'active' if item else 'ambiguous'
        if not recorded and chosen['spell'] in ('Food', 'Drink'): status = 'recovery'
        # PRE_COMBAT (9) is Chronicle's projection of a timestamped out-of-combat
        # instant observation, not an ACTIVE_AT_PULL (7) snapshot. Preserve the use.
        # Generic Food/Drink and aura/heal-only groups remain outside auto-costing.
        eligible = status == 'inferred' and any(e['kind'] in (2, 9) and e['consumed'] for e in evidence)
        name = CATALOG.get(str(item), {}).get('name') or ITEM_NAMES.get(str(item)) or chosen['name'] or chosen['spell'] or 'Unidentified consumable'
        candidates = sorted({i for e in evidence for i in e['candidates']} | exact)
        candidate_details = [dict(item=i, name=CATALOG.get(str(i), {}).get('name') or ITEM_NAMES.get(str(i), 'Item '+str(i))) for i in candidates]
        containing = [e for e in encounters if timestamp and e['start'] <= timestamp <= e['end']]
        following = [e for e in encounters if timestamp and e['start'] > timestamp]
        projections = sorted({e['encounter'] for e in evidence})
        projected = [e for e in encounters if e['id'] in projections]
        prior = [e for e in encounters if timestamp and e['end'] < timestamp]
        assigned = (containing[0]['id'] if containing else min(following, key=lambda e:e['start'])['id'] if following else
                    max(prior, key=lambda e:e['end'])['id'] if prior else
                    min(projected, key=lambda e:e['start'])['id'] if projected else '')
        reason = ('Item ID and use timestamp recorded' if status == 'observed' else
                  'One compatible item and a timestamped cast/out-of-combat use; eligible estimate' if eligible else
                  'One compatible item, but no cast proves a new use' if status == 'inferred' else
                  'Effect already active; use time unknown' if status == 'active' else
                  'Generic food/drink observations may repeat' if status == 'recovery' else
                  'Several or conflicting item candidates; no automatic selection')
        meta = CATALOG.get(str(item), {})
        ledger.append(dict(id=consume, player=player, item=item, name=name, status=status, quantity=1,
            candidates=candidates, candidateDetails=candidate_details, charges=meta.get('charges',1),
            free=meta.get('free',False), category=category(name), timestamp=timestamp, itemSource='recorded' if recorded else 'effect' if item else 'unknown',
            effectName=chosen['spell'], effectSpellId=chosen.get('spell_id',0),
            encounter=assigned, projections=projections, eligible=eligible, reason=reason,
            evidence=[dict(id=e['evidence'],kind=e['kind'],confidence=e['confidence'],spell=e['spell'],
                           spellId=e.get('spell_id',0),consumed=e['consumed'],observed=e['observed']) for e in evidence]))
    # Never merge by mere proximity: two actual uses can be close together.
    # Correlate a cast with a direct item only at the exact same timestamp/item/player.
    direct = {(r['player'],r['item'],r['timestamp']):r for r in ledger if r['status']=='observed'}
    filtered=[]; correlated=0
    for row in ledger:
        match=direct.get((row['player'],row['item'],row['timestamp']))
        if row['status']=='inferred' and match and row['timestamp']:
            match['evidence'].extend(row['evidence']);match.setdefault('correlatedIds',[]).append(row['id']);correlated+=1
        else: filtered.append(row)
    rows = defaultdict(int)
    for r in filtered: rows[(r['player'],r['item'],r['name'],r['status'],tuple(r['candidates']))] += 1
    return dict(schema=2,analysisVersion=2,name=instance.get('name'),guild=instance.get('guild',{}).get('name'),
        realm=instance.get('realm_name'),slug=instance.get('slug'),players=players,encounters=encounters,
        start=min((e['start'] for e in encounters),default=0),end=max((e['end'] for e in encounters),default=0),
        ledger=filtered,rows=[dict(player=p,item=i,name=n,status=s,candidates=list(c),quantity=q,
            charges=CATALOG.get(str(i),{}).get('charges',1),free=CATALOG.get(str(i),{}).get('free',False))
            for (p,i,n,s,c),q in sorted(rows.items())],observations=len(events),evidence=len(seen),
        diagnostics=dict(correlated=correlated,groups=len(filtered),
                         statuses=dict(Counter(r['status'] for r in filtered))))
