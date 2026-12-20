"""Relay JR Central's public Tokaido Shinkansen train-position data (delay per train) as a small JSON
the web page can read (the source has no CORS header). Run by .github/workflows/live.yml."""
import json, sys, time, urllib.request
U = 'https://traininfo.jr-central.co.jp/shinkansen/var/train_info/'
KIND = {'1': 'ひかり', '2': 'こだま', '6': 'のぞみ', '10': 'みずほ', '11': 'さくら'}
def get(f, tries=3):
    # the source sometimes answers with an empty or HTML page (late night, maintenance): retry, then give up quietly
    for i in range(tries):
        try:
            req = urllib.request.Request(U + f, headers={'User-Agent': 'Mozilla/5.0 (shinkansen-island relay)'})
            return json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8-sig'))
        except Exception as e:
            err = e
            if i < tries - 1: time.sleep(5)
    raise err
def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
out = {'t': int(time.time()), 'src': 'JR東海「東海道新幹線旅客案内」', 'trains': {}, 'stop': {}, 'status': []}
try:
    loc = get('train_location_info.json')['trainLocationInfo']
except Exception as e:
    print('source not available, keeping the last delay.json:', repr(e)[:200])
    sys.exit(0)
for part in ('atStation', 'betweenStation'):
    for lst in loc.get(part, {}).get('bounds', {}).values():
        for s in lst:
            for t in s.get('trains', []):
                k = KIND.get(str(t.get('train')))
                if k: out['trains'][f"{k}|{int(t['trainNumber'])}"] = int(t.get('delay') or 0)
try:
    st = get('service_status.json').get('serviceStatusInfo', {})
    out['status'] = [x for x in strings(st.get('data', [])) if len(x) > 6][:3]
except Exception: pass
try:
    for lst in get('suspension_info.json').get('suspensionInfo', {}).get('bounds', {}).values():
        for t in lst:
            k = KIND.get(str(t.get('train')))
            if k: out['stop'][f"{k}|{int(t['trainNumber'])}"] = 'part' if t.get('partFlag') else 'all'
except Exception: pass
json.dump(out, open('delay.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out['trains']), 'trains', len(out['stop']), 'suspended')
