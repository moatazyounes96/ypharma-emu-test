import subprocess, re, time, os, shlex, json
import xml.etree.ElementTree as ET
OUT = 'out'
os.makedirs(OUT, exist_ok=True)
EMAIL = 'qa-user@example.invalid'
PW = 'tLsKmO8uTTa7CfbAAa1!'
PKG = 'com.ypharma.app'
n = 0
REP = open(OUT + '/report.txt', 'w')

def log(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True)
    REP.write(s + '\n'); REP.flush()

def adb(*a, binary=False):
    r = subprocess.run(['adb'] + list(a), capture_output=True)
    return r.stdout if binary else r.stdout.decode('utf8', 'ignore')

def shot(name):
    global n
    n += 1
    f = '%s/%02d_%s.png' % (OUT, n, name)
    open(f, 'wb').write(adb('exec-out', 'screencap', '-p', binary=True))
    return f

def dump():
    for _ in range(3):
        adb('shell', 'uiautomator', 'dump', '/sdcard/u.xml')
        x = adb('exec-out', 'cat', '/sdcard/u.xml')
        try:
            root = ET.fromstring(x[x.index('<'):])
            out = []
            for e in root.iter('node'):
                b = list(map(int, re.findall(r'\d+', e.get('bounds'))))
                out.append(dict(text=e.get('text') or '', desc=e.get('content-desc') or '', cls=e.get('class') or '',
                                click=e.get('clickable') == 'true', b=b, cx=(b[0]+b[2])//2, cy=(b[1]+b[3])//2,
                                focused=e.get('focused') == 'true'))
            return out
        except Exception:
            time.sleep(1)
    return []

def texts(ns):
    return [ (x['text'] or x['desc']) for x in ns if (x['text'] or x['desc'])]

def find(pat, ns=None, nth=0):
    ns = ns if ns is not None else dump()
    m = [x for x in ns if re.search(pat, x['text'] or '', re.I) or re.search(pat, x['desc'] or '', re.I)]
    return m[nth] if len(m) > nth else None

def tap(pat, nth=0, wait=1.5):
    x = find(pat, nth=nth)
    if not x:
        log('  [tap miss]', pat)
        return False
    adb('shell', 'input', 'tap', str(x['cx']), str(x['cy']))
    time.sleep(wait)
    return True

def tapxy(x, y, wait=1.5):
    adb('shell', 'input', 'tap', str(x), str(y)); time.sleep(wait)

def typ(s):
    adb('shell', 'input', 'text', shlex.quote(s.replace(' ', '%s')))

def key(k):
    adb('shell', 'input', 'keyevent', str(k))

def swipe_up(dist=0.5):
    adb('shell', 'input', 'swipe', '540', '1700', '540', str(int(1700 - 1700 * dist)), '350'); time.sleep(1)

def step(name, scroll=0):
    time.sleep(1)
    ns = dump()
    f = shot(name)
    log('== %s (%s)' % (name, f))
    log('   texts:', ' | '.join(texts(ns))[:900])
    for i in range(scroll):
        swipe_up(0.45)
        ns2 = dump()
        f = shot('%s_scroll%d' % (name, i + 1))
        log('   scroll%d texts:' % (i + 1), ' | '.join(texts(ns2))[:700])
    return ns

def dismiss():
    for _ in range(4):
        if find(r'^(Allow|While using the app|Got it|Skip|Not now|Later|OK|Close|Dismiss)$'):
            tap(r'^(Allow|While using the app|Got it|Skip|Not now|Later|OK|Close|Dismiss)$')
        else:
            break

def guard(fn, name):
    try:
        fn()
    except Exception as e:
        log('!! step failed', name, repr(e))

def clear_field():
    for _ in range(25):
        key(67)
    key(123)
    for _ in range(25):
        key(67)

def pwlen():
    for x in dump():
        if x['text'] and set(x['text']) == {'\u2022'}:
            return len(x['text'])
    return -1

def typ_pw(pw):
    for meth in ('plain', 'plain'):
        for _ in range(30):
            key(67)
        key(123)
        for _ in range(30):
            key(67)
        for part in re.split(r'(!)', pw):
            if part == '!':
                if meth == 'esc':
                    adb('shell', 'input', 'text', "'\\!'")
                elif meth == 'combo':
                    adb('shell', 'input', 'keycombination', '59', '8')
                else:
                    adb('shell', 'input', 'text', '!')
            elif part:
                adb('shell', 'input', 'text', part)
        time.sleep(.5)
        L = pwlen()
        log('  pw typed via', meth, 'dots', L, 'expected', len(pw))
        if L == len(pw):
            return True
    return False

def login():
    tap(r'name@example\.com')
    for _ in range(40):
        key(67)
    typ(EMAIL); time.sleep(1)
    log('  email field now:', [t for t in texts(dump()) if 'ypqa' in t or 'moata' in t])
    tap(r'Enter your password'); typ_pw(PW); time.sleep(.5)
    log('  email after pw:', [t for t in texts(dump()) if 'ypqa' in t or 'moata' in t])
    key(4); time.sleep(1)
    step('login_filled')
    tap(r'Sign In to ypharma', wait=8)

def launch():
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
    for _ in range(30):
        if find(r'Sign In to ypharma'):
            return True
        time.sleep(1.5)
    return False

def listing(tag):
    ns = dump()
    log('   [%s] clickable:' % tag, ' | '.join('%s@(%d,%d)' % ((x['text'] or x['desc'])[:25], x['cx'], x['cy']) for x in ns if x['click'])[:1500])
    return ns

def do_search(q, tag):
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    if not fld:
        tap(r'search|بحث')
        ns = dump()
        fld = next((x for x in ns if 'EditText' in x['cls']), None)
    if fld:
        tapxy(fld['cx'], fld['cy'])
    clear_field(); typ(q); time.sleep(.5); key(66); time.sleep(5)
    return step(tag, scroll=2)

def tour(p):
    global n
    time.sleep(3); dismiss()
    ns = step(p + '_home', scroll=2)
    listing(p + ' home')
    ns = dump()
    nav = sorted([x for x in ns if x['click'] and x['cy'] > 2000 and (x['text'] or x['desc'])], key=lambda x: x['cx'])
    log('  bottom nav:', [(x['text'] or x['desc']) for x in nav])
    for x in nav:
        def f(x=x):
            tapxy(x['cx'], x['cy'], wait=3); dismiss()
            step('%s_nav_%s' % (p, re.sub(r'\W+', '', (x['text'] or x['desc']))[:12] or 'x'), scroll=3)
            listing(p + ' nav ' + (x['text'] or x['desc']))
        guard(f, 'nav')
    # find the tab that has a search field
    for x in nav:
        tapxy(x['cx'], x['cy'], wait=3)
        if any('EditText' in y['cls'] for y in dump()):
            break
    guard(lambda: do_search('para', p + '_s_para'), 'para')
    listing(p + ' para results')
    for q in ['amox', 'vecovartec', 'xqzxqz', 'a', 'panadol', 'باراسيتامول']:
        guard(lambda q=q: do_search(q, p + '_s_' + ('ar' if ord(q[0]) > 1000 else q)), q)
    guard(lambda: do_search('vecovartec', p + '_s_vv'), 'vv')
    ns = dump()
    # chips: clickable short labels in the upper area
    chips = [x for x in ns if x['click'] and 250 < x['cy'] < 700 and (x['text'] or x['desc']) and len(x['text'] or x['desc']) < 22]
    log('  chips:', [(x['text'] or x['desc']) for x in chips])
    for x in chips[:6]:
        def f(x=x):
            tapxy(x['cx'], x['cy'], wait=4)
            step('%s_chip_%s' % (p, re.sub(r'\W+', '', (x['text'] or x['desc']))[:10] or 'x'))
        guard(f, 'chip')
    guard(lambda: do_search('vecovartec', p + '_s_vv2'), 'vv2')
    def details():
        ns = dump()
        c = [x for x in ns if re.search(r'vecovartec|فيكو', x['text'] + x['desc'], re.I) and x['cy'] > 450 and 'EditText' not in x['cls']]
        log('  result candidates:', len(c))
        if c:
            tapxy(c[0]['cx'], c[0]['cy'], wait=5)
        step(p + '_details', scroll=4)
        listing(p + ' details')
    guard(details, 'details')
    def prices():
        for _ in range(6):
            if find(r'Pharmacy prices|prices|أسعار|الأسعار'):
                break
            swipe_up(0.4)
        if tap(r'Pharmacy prices|prices|أسعار|الأسعار', wait=6):
            step(p + '_prices_sheet', scroll=2)
            listing(p + ' prices')
            key(4); time.sleep(1)
    guard(prices, 'prices')
    for _ in range(3):
        key(4); time.sleep(1)
    step(p + '_after_back')
    def lang():
        if tap(r'^ع$|^EN$|^English$', wait=3):
            step(p + '_lang_switch', scroll=1)
    guard(lang, 'lang')

adb('shell', 'settings', 'put', 'global', 'window_animation_scale', '0')
if launch():
    step('login_screen')
    guard(lambda: tap(r'Continue as Guest', wait=5), 'guest')
    tour('guest')
else:
    log('!! login screen never appeared')
adb('shell', 'pm', 'clear', PKG)
time.sleep(2)
if launch():
    guard(login, 'login')
    for _ in range(10):
        ns = dump()
        if not find(r'Sign In to ypharma', ns):
            break
        time.sleep(2)
    tour('user')
open(OUT + '/crash.txt', 'w').write(adb('logcat', '-d', '-s', 'AndroidRuntime:E'))
open(OUT + '/logcat_ypharma.txt', 'w').write(adb('logcat', '-d', '-t', '3000'))
log('DONE')
