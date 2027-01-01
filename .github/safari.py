# Plays the film of the website in the real Safari of a Mac and of a simulated iPhone, and photographs the pages on the iPhone. Needs a Mac with Xcode, nothing else.
# A small page on this Mac holds the film just as the website has it, plays it without sound and tells this script how far it got.
import http.server, json, os, pathlib, re, subprocess, sys, threading, time, urllib.parse, urllib.request
BASE = os.environ.get('BASE', 'https://stadiummanager.app').rstrip('/'); S = pathlib.Path('shots'); S.mkdir(exist_ok=True); said = {}; bad = []
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (check of stadiummanager.app)'}), timeout=60).read().decode()
video = re.search(r'<video.*?</video>', get(BASE + '/fr/'), re.S)[0]; sources = [(urllib.parse.urljoin(BASE + '/fr/', a), b) for a, b in re.findall(r'<source src="([^"]+)" type="([^"]+)"', video)]; print('the film:', sources)
PAGE = '''<!doctype html><meta name="viewport" content="width=device-width"><body><video id="a" muted playsinline autoplay width="170">%s</video> <video id="b" muted playsinline autoplay width="170" src="%s"></video><script>
const who = new URLSearchParams(location.search).get('who'), s = v => JSON.stringify({file: v.currentSrc.split('/').slice(-2).join('/'), at: +v.currentTime.toFixed(2), of: v.duration, ready: v.readyState, paused: v.paused, size: v.videoWidth + 'x' + v.videoHeight, error: v.error && v.error.code + ' ' + v.error.message, said: v.title});
const say = when => fetch('/say?' + new URLSearchParams({who, when, pieces: s(a), whole: s(b), agent: navigator.userAgent}));
[a, b].forEach(v => v.play().catch(e => { v.title = e.name; })); setTimeout(() => { say('start'); a.currentTime = b.currentTime = 21; setTimeout(() => say('jump'), 6000); }, 12000);</script>''' % (''.join(f'<source src="{u}" type="{t}">' for u, t in sources), sources[-1][0])
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        u = urllib.parse.urlparse(s.path); q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        if u.path == '/say': said[q['who'], q['when']] = q; print(q['who'], q['when'], '\n   in pieces:', q['pieces'], '\n   one file: ', q['whole'], flush=True)
        t = PAGE.encode() if u.path == '/' else b''; s.send_response(200 if t or u.path == '/say' else 404); s.send_header('Content-Type', 'text/html; charset=utf-8'); s.send_header('Content-Length', str(len(t))); s.end_headers(); s.wfile.write(t)
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1', 8765), H).serve_forever, daemon=True).start()
def wait(who, go, tries=4):
    for _ in range(tries):                                                               # a phone that has just started often misses its first page
        go(); end = time.time() + 75
        while time.time() < end and (who, 'jump') not in said: time.sleep(1)
        if (who, 'jump') in said: break
    one, two = said.get((who, 'start')), said.get((who, 'jump'))
    if not two: return bad.append(f'{who}: no answer')
    print('  ', who, one['agent']); ok = json.loads(one['pieces'])['at'] > 2 and json.loads(two['pieces'])['at'] > 21.5
    if not ok: bad.append(f'{who}: the film does not play')
def sim(*a, **k): return subprocess.run(['xcrun', 'simctl', *a], **{'timeout': 900, **k})
def phone():
    have = json.loads(subprocess.check_output(['xcrun', 'simctl', 'list', 'devices', 'available', '-j']))['devices']
    v, n, name, udid = max((tuple(int(x) for x in k.split('iOS-')[1].split('-')), int(m[1]), d['name'], d['udid']) for k, l in have.items() if 'iOS-' in k for d in l if (m := re.fullmatch(r'iPhone (\d+)(?: Pro)?', d['name'])))
    print('simulated phone:', name, 'iOS', '.'.join(map(str, v)), flush=True); sim('boot', udid); sim('bootstatus', udid, '-b', stdout=subprocess.DEVNULL); time.sleep(20); return udid
FILM = os.environ.get('WHAT', 'film') != 'pictures'
if FILM: wait('mac', lambda: subprocess.run(['open', '-a', 'Safari', 'http://localhost:8765/?who=mac']))
try:
    p = phone()
    if FILM: wait('iphone', lambda: sim('openurl', p, 'http://localhost:8765/?who=iphone')); sim('io', p, 'screenshot', str(S / 'iphone-film.png'))
    else: sim('openurl', p, BASE + '/fr/'); time.sleep(45)                               # the first page of a phone that has just started takes long
    for what, path in (('home', '/'), ('fr', '/fr/'), ('football', '/fr/football/'), ('hockey', '/fr/hockey-sur-glace/'), ('guide', '/fr/guide/'), ('help', '/fr/aide/'), ('lost', '/not-a-page'), ('fans', '/fr/#fans'), ('filmpart', '/fr/#film'), ('next', '/fr/#next')):
        sim('openurl', p, BASE + path); time.sleep(16); sim('io', p, 'screenshot', str(S / f'iphone-{what}.png'), stderr=subprocess.DEVNULL)
except Exception as e: bad.append(f'iphone: {e}')
print('\n'.join(['', 'PROBLEMS:'] + bad) if bad else '\neverything works'); sys.exit(bool(bad))
