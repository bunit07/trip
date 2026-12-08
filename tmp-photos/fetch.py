import json, urllib.request, urllib.parse, time
UA = {'User-Agent': 'trip-photo-fetch/1.0 (GitHub Actions; one-off)'}
out = {}
for line in open('tmp-photos/list.txt'):
    line = line.strip()
    if not line: continue
    key, name = line.split('|', 1)
    q = urllib.parse.urlencode({'action': 'query', 'titles': 'File:' + name, 'prop': 'imageinfo',
        'iiprop': 'url|extmetadata|size', 'iiurlwidth': 960, 'format': 'json'})
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + q, headers=UA)))
        page = next(iter(r['query']['pages'].values()))
        ii = page['imageinfo'][0]
        md = ii.get('extmetadata', {})
        g = lambda k: md.get(k, {}).get('value')
        url = ii.get('thumburl') or ii['url']
        data = urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read()
        open(f'tmp-photos/{key}.jpg', 'wb').write(data)
        out[key] = {'file': name, 'artist': g('Artist'), 'license': g('LicenseShortName'), 'page': ii.get('descriptionurl'), 'size': [ii.get('width'), ii.get('height')]}
    except Exception as e:
        out[key] = {'file': name, 'error': repr(e)}
    time.sleep(1)
json.dump(out, open('tmp-photos/meta.json', 'w'), indent=1, ensure_ascii=False)
