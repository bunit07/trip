import json, urllib.request, urllib.error, urllib.parse, time
UA = {'User-Agent': 'trip-photo-fetch/1.0 (GitHub Actions; one-off)'}
import os
out = json.load(open('tmp-photos/meta.json')) if os.path.exists('tmp-photos/meta.json') else {}
def get(u):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA)).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(20 * (i + 1))
    raise RuntimeError('429 x5')
for line in open('tmp-photos/list.txt'):
    line = line.strip()
    if not line: continue
    key, name = line.split('|', 1)
    q = urllib.parse.urlencode({'action': 'query', 'titles': 'File:' + name, 'prop': 'imageinfo',
        'iiprop': 'url|extmetadata|size', 'iiurlwidth': 960, 'format': 'json'})
    try:
        r = json.loads(get('https://commons.wikimedia.org/w/api.php?' + q))
        page = next(iter(r['query']['pages'].values()))
        ii = page['imageinfo'][0]
        md = ii.get('extmetadata', {})
        g = lambda k: md.get(k, {}).get('value')
        url = ii.get('thumburl') or ii['url']
        data = get(url)
        open(f'tmp-photos/{key}.jpg', 'wb').write(data)
        out[key] = {'file': name, 'artist': g('Artist'), 'license': g('LicenseShortName'), 'page': ii.get('descriptionurl'), 'size': [ii.get('width'), ii.get('height')]}
    except Exception as e:
        out[key] = {'file': name, 'error': repr(e)}
    time.sleep(8)
json.dump(out, open('tmp-photos/meta.json', 'w'), indent=1, ensure_ascii=False)
