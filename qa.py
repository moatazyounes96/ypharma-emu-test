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

adb('shell', 'settings', 'put', 'global', 'window_animation_scale', '0')
adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
time.sleep(1.2); shot('splash_a')
time.sleep(1.5); shot('splash_b')
for _ in range(30):
    if find(r'Sign In to ypharma'):
        break
    time.sleep(1.5)
ns = step('login_screen')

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
guard(login, 'login')
for _ in range(10):
    ns = dump()
    if find(r'Medicines', ns) and not find(r'Sign In to ypharma', ns):
        break
    time.sleep(2)
dismiss()
step('home_after_login', scroll=2)
dismiss()

for tab in ['Reminders', 'talk', 'Settings']:
    def f(tab=tab):
        tap('^' + tab + '$', wait=3)
        dismiss()
        step('tab_' + tab, scroll=3)
    guard(f, tab)
tap(r'^Medicines$', wait=3)

def search(q, tag):
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    if fld:
        tapxy(fld['cx'], fld['cy'])
    else:
        tap(r'Search')
    clear_field(); typ(q); time.sleep(.5); key(66); time.sleep(5)
    return step('search_' + tag, scroll=2)

guard(lambda: search('para', 'para'), 'search para')
for chip in ['Human Medicines', 'Supplements', 'Herbal', 'Cosmetics', 'All']:
    def f(chip=chip):
        if tap('^' + chip, wait=4):
            step('chip_' + chip.replace(' ', '_'))
    guard(f, chip)
guard(lambda: tap(r'^All$', wait=4), 'all')
for q, tag in [('amox', 'amox'), ('vecovartec', 'vecovartec'), ('xqzxqz', 'noresult'), ('a', 'short'), ('panadol', 'panadol')]:
    guard(lambda q=q, tag=tag: search(q, tag), tag)

guard(lambda: search('vecovartec', 'vv'), 'again')
def details():
    ns = dump()
    c = [x for x in ns if re.search(r'vecovartec', x['text'] + x['desc'], re.I) and x['cy'] > 450]
    if c:
        tapxy(c[0]['cx'], c[0]['cy'], wait=5)
    step('details_top', scroll=4)
guard(details, 'details')
def prices():
    for _ in range(5):
        if find(r'Pharmacy prices'):
            break
        swipe_up(0.4)
    if tap(r'Pharmacy prices', wait=6):
        step('prices_sheet', scroll=2)
        tap(r'^Close$', wait=1)
guard(prices, 'prices')
for _ in range(3):
    key(4); time.sleep(1)
step('after_back')
guard(lambda: (tap(r'^ع$', wait=3), step('lang_switch', scroll=1)), 'lang')
adb('logcat', '-d', '-s', 'AndroidRuntime:E', 'System.err:W')
open(OUT + '/crash.txt', 'w').write(adb('logcat', '-d', '-s', 'AndroidRuntime:E'))
open(OUT + '/logcat_ypharma.txt', 'w').write(adb('logcat', '-d', '-t', '3000'))
log('DONE')
