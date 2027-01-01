# Plays the film and looks at the pages in Safari on a Mac and on a simulated iPhone. Needs a Mac with Xcode, nothing else. Speaks WebDriver by itself.
import base64, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.request
BASE = os.environ.get('BASE', 'https://stadiummanager.app').rstrip('/'); OLD = 'https://bdubois-builds.github.io/full-house-site/'; PORT = 4455; S = pathlib.Path('shots'); S.mkdir(exist_ok=True); bad = []
def call(way, path, body=None, wait=60):
    r = urllib.request.Request(f'http://127.0.0.1:{PORT}{path}', method=way, data=None if body is None else json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    try: return json.load(urllib.request.urlopen(r, timeout=wait))['value']
    except urllib.error.HTTPError as e: raise RuntimeError(e.read().decode()[:400]) from None
class Browser:
    def __init__(s, name, caps): s.name = name; s.id = call('POST', '/session', {'capabilities': {'alwaysMatch': {'browserName': 'safari', **caps}}}, 420)['sessionId']
    def go(s, url): call('POST', f'/session/{s.id}/url', {'url': url}, 90)
    def js(s, code): return call('POST', f'/session/{s.id}/execute/sync', {'script': code, 'args': []})
    def click(s, css): e = list(call('POST', f'/session/{s.id}/element', {'using': 'css selector', 'value': css}).values())[0]; call('POST', f'/session/{s.id}/element/{e}/click', {})
    def shot(s, what): (S / f'{s.name}-{what}.png').write_bytes(base64.b64decode(call('GET', f'/session/{s.id}/screenshot')))
    def size(s, w, h): call('POST', f'/session/{s.id}/window/rect', {'width': w, 'height': h})
    def end(s): call('DELETE', f'/session/{s.id}')
STATE = "const v = document.querySelector('.screen video'); return {file: v.currentSrc.split('/').slice(-2).join('/'), at: +v.currentTime.toFixed(2), of: v.duration, ready: v.readyState, paused: v.paused, error: v.error && v.error.code + ' ' + v.error.message, size: v.videoWidth + 'x' + v.videoHeight}"
def film(b, page):
    b.go(f'{BASE}{page}#film'); time.sleep(2); b.click('.screen .play'); time.sleep(7); one = b.js(STATE); b.shot('film'); print(b.name, page, 'film after 7 s:', one)
    b.js("document.querySelector('.screen video').currentTime = 21"); time.sleep(4); two = b.js(STATE); print(b.name, page, 'after a jump to 21 s:', two)
    if not (one['at'] > 2 and two['at'] > 21.5): bad.append(f'{b.name}: the film does not play')
def whole(b):                                                                            # only to know: would the single file have played here?
    b.js("const v = document.createElement('video'); v.id = 'one'; v.muted = true; v.playsInline = true; v.src = '/a/film/stadium-manager-fr.mp4'; document.body.append(v); v.play().catch(e => { v.title = e.name + ' ' + e.message; })"); time.sleep(9)
    print(b.name, 'the single file, sent whole:', b.js("const v = document.getElementById('one'); return {at: v.currentTime, ready: v.readyState, error: v.error && v.error.code + ' ' + v.error.message, said: v.title}"))
def look(b):
    for what, url in (('home', '/'), ('fr', '/fr/'), ('soccer', '/fr/football/'), ('hockey', '/fr/hockey-sur-glace/'), ('guide', '/fr/guide/'), ('help', '/fr/aide/'), ('lost', '/not-a-page')):
        b.go(BASE + url); time.sleep(2); b.shot(what); wide = b.js('return [document.documentElement.scrollWidth, innerWidth]')
        if wide[0] > wide[1]: bad.append(f'{b.name} {url}: {wide[0]} wide in {wide[1]}')
    b.go(BASE + '/fr/'); b.js("document.querySelector('#fans').scrollIntoView()"); time.sleep(2); b.shot('fans')
def roads(b):
    for a, to in ((OLD + 'support.html', '/help/'), (OLD + 'support.html#fr', '/fr/aide/'), (OLD + 'privacy.html#fr', '/fr/confidentialite/'), (OLD + 'fr/', '/fr/'), (BASE.replace('://', '://www.') + '/fr/guide/', '/fr/guide/')):
        b.go('about:blank'); b.go(a); time.sleep(3); got = b.js('return location.href'); print(b.name, a, '→', got)
        if got.split('#')[0] != BASE + to: bad.append(f'{b.name}: {a} leads to {got}')
def phone():
    have = json.loads(subprocess.check_output(['xcrun', 'simctl', 'list', 'devices', 'available', '-j']))['devices']
    best = max(((tuple(int(x) for x in k.split('iOS-')[1].split('-')), d['name'], d['udid']) for k, v in have.items() if 'iOS-' in k for d in v if d['name'].startswith('iPhone') and not d['name'].endswith(('Max', 'Plus', 'e', 'Air', 'Duo'))), key=lambda x: (x[0], x[1]))
    print('simulated phone:', best[1], 'iOS', '.'.join(map(str, best[0]))); subprocess.run(['xcrun', 'simctl', 'boot', best[2]]); subprocess.run(['xcrun', 'simctl', 'bootstatus', best[2], '-b'], timeout=600, stdout=subprocess.DEVNULL); return best[2]
driver = subprocess.Popen(['safaridriver', '-p', str(PORT)]); time.sleep(3)
for name, caps in (('mac', lambda: {}), ('iphone', lambda: {'platformName': 'iOS', 'safari:useSimulator': True, 'safari:deviceUDID': phone()})):
    b = None
    try:
        b = Browser(name, caps()); print(name, b.js('return navigator.userAgent'))
        if name == 'mac': b.size(1280, 900)
        for step in (lambda: film(b, '/fr/'), lambda: whole(b), lambda: film(b, '/'), lambda: look(b), lambda: roads(b)):
            try: step()
            except Exception as e: bad.append(f'{name}: {e}'); print(name, 'stopped:', e)
    except Exception as e: bad.append(f'{name}: {e}'); print(name, 'did not start:', e)
    finally:
        try: b and b.end()
        except Exception as e: print(name, 'did not close:', e)
driver.terminate(); print('\n'.join(['', 'PROBLEMS:'] + bad) if bad else '\neverything works'); sys.exit(bool(bad))
