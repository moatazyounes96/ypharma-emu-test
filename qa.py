import subprocess, re, time, os, shlex, json
import xml.etree.ElementTree as ET
OUT = 'out'
os.makedirs(OUT, exist_ok=True)
EMAIL = ''
PW = ''
PKG = 'com.ypharma.app'
n = 0
MODE = 'owner'
CRED = ('qa-user@example.invalid', 'qa-user@example.invalid')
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

def chunks(v, k=3):
    return [v[i:i+k] for i in range(0, len(v), k)]

def clear_all():
    for _ in range(3):
        key(123)
        for _ in range(30):
            key(67)

def typ_slow(v):
    for c in chunks(v):
        adb('shell', 'input', 'text', shlex.quote(c.replace(' ', '%s')))
        time.sleep(0.35)

def field_text(pat):
    for x in dump():
        if re.search(pat, x['text'] or '', re.I):
            return x['text']
    return None

def login(email, pw):
    for attempt in range(4):
        tap(r'name@example\.com|@', wait=1)
        clear_all(); typ_slow(email); time.sleep(.8)
        got = field_text(r'^[^ ]+@[^ ]+$')
        ok_email = got is not None and got.lower() == email.lower()
        log('  login attempt', attempt, 'email ok', ok_email, 'len', len(got or ''), 'expected', len(email))
        if not ok_email:
            continue
        tap(r'Enter your password|^\u2022+$', wait=1)
        clear_all(); typ_slow(pw); time.sleep(.8)
        L = pwlen()
        log('  pw dots', L, 'expected', len(pw))
        if L == len(pw):
            key(4); time.sleep(1)
            step('login_filled')
            tap(r'Sign In to ypharma', wait=10)
            return True
    return False

def launch():
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
    for _ in range(30):
        if find(r'Sign In to ypharma'):
            return True
        time.sleep(1.5)
    return False

NAVX = {'Medicines': 135, 'Reminders': 405, 'talk': 675, 'Settings': 945}
NAVY = 2054
def nav(name, wait=3):
    tapxy(NAVX[name], NAVY, wait=wait)

def listing(tag):
    ns = dump()
    log('   [%s] clickable:' % tag, ' | '.join('(%d,%d)' % (x['cx'], x['cy']) for x in ns if x['click'])[:900])
    return ns

def home():
    for _ in range(6):
        if find(r'What are you looking for'):
            return True
        key(4); time.sleep(1.2)
    nav('Medicines')
    return bool(find(r'What are you looking for'))

def run_search(q, tag):
    home()
    tapxy(540, 497, wait=3)
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    if fld:
        tapxy(fld['cx'], fld['cy'], wait=1.5)
    else:
        log('  (no EditText after tapping home search bar)')
    clear_all(); typ_slow(q); time.sleep(3); 
    step(tag + '_typed')
    key(66); time.sleep(5)
    step(tag, scroll=2)
    listing(tag)

def tour(p):
    time.sleep(3); dismiss()
    step(p + '_home', scroll=2)
    for name in ['Reminders', 'talk', 'Settings']:
        def f(name=name):
            nav(name, wait=3); dismiss()
            step('%s_tab_%s' % (p, name), scroll=3)
            listing('%s tab %s' % (p, name))
        guard(f, name)
    nav('Medicines', wait=3)
    for i, (x, y) in enumerate([(285, 675), (795, 675), (285, 994), (795, 994)]):
        def f(x=x, y=y, i=i):
            home(); tapxy(x, y, wait=5)
            step('%s_cat%d' % (p, i), scroll=2)
            listing('%s cat%d' % (p, i))
        guard(f, 'cat')
    def tools():
        home()
        for k in range(3):
            swipe_up(0.5)
        step(p + '_quicktools')
        listing(p + ' quicktools')
        for label in ['Dose calc', 'Interactions', 'Alternatives', 'Look-alike', 'Storage']:
            def g(label=label):
                home()
                for _ in range(3):
                    swipe_up(0.5)
                if tap(r'^' + label, wait=4):
                    step('%s_tool_%s' % (p, re.sub(r'\W', '', label)), scroll=2)
                    listing('%s tool %s' % (p, label))
            guard(g, label)
    guard(tools, 'tools')
    for q, tag in [('para', 'para'), ('amox', 'amox'), ('vecovartec', 'vecovartec'), ('xqzxqz', 'noresult'), ('a', 'short'), ('panadol', 'panadol')]:
        guard(lambda q=q, tag=tag: run_search(q, '%s_s_%s' % (p, tag)), tag)
    def details():
        run_search('vecovartec', p + '_s_vv')
        ns = dump()
        c = sorted([x for x in ns if x['click'] and 500 < x['cy'] < 1900], key=lambda x: x['cy'])
        log('  result rows:', len(c))
        if c:
            tapxy(c[0]['cx'], c[0]['cy'], wait=6)
        step(p + '_details', scroll=4)
        listing(p + ' details')
        for _ in range(6):
            if find(r'Pharmacy prices|prices|\u0623\u0633\u0639\u0627\u0631'):
                break
            swipe_up(0.4)
        if tap(r'Pharmacy prices|prices|\u0623\u0633\u0639\u0627\u0631', wait=6):
            step(p + '_prices_sheet', scroll=2)
            listing(p + ' prices')
    guard(details, 'details')
    def lang():
        home()
        tapxy(985, 207, wait=3)
        step(p + '_lang_switch', scroll=1)
        nav('Settings'); step(p + '_lang_settings', scroll=1)
        nav('Medicines'); tapxy(985, 207, wait=3)
    guard(lang, 'lang')

def fg():
    o = adb('shell', 'dumpsys', 'window')
    m = re.search(r'mCurrentFocus=.*?(\S+)\}', o)
    return m.group(1) if m else '?'

def fill_all(vals):
    ns = dump()
    eds = [x for x in ns if 'EditText' in x['cls']]
    log('  edit fields:', len(eds))
    for x, v in zip(eds, vals):
        tapxy(x['cx'], x['cy'], wait=.8)
        clear_all(); typ_slow(v); time.sleep(.5)
    key(4); time.sleep(.8)

def tap_any(pat, wait=3):
    return tap(pat, wait=wait)

def extras(p):
    log('#### EXTRAS (behavior checks) for', p)
    # back-button flows
    def backflow():
        home(); tapxy(285, 675, wait=5)
        key(4); time.sleep(2)
        log('  back from category -> home screen shown:', bool(find(r'What are you looking for')))
        step(p + '_x_back_from_category')
        nav('Reminders'); nav('Settings'); nav('Medicines')
        key(4); time.sleep(2)
        log('  back on a bottom tab goes to:', 'home' if find(r'What are you looking for') else fg())
        step(p + '_x_back_on_tab')
        for _ in range(2):
            key(4); time.sleep(1.5)
        log('  after back x3 foreground:', fg())
        step(p + '_x_after_exit')
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(6)
        log('  relaunch after exit:', fg(), 'home visible:', bool(find(r'What are you looking for')))
        step(p + '_x_relaunch')
    guard(backflow, 'backflow')
    # search history
    def history():
        run_search('para', p + '_x_hist_a')
        run_search('amox', p + '_x_hist_b')
        home(); tapxy(285, 675, wait=5)
        ns = dump(); fld = next((x for x in ns if 'EditText' in x['cls']), None)
        if fld:
            tapxy(fld['cx'], fld['cy'], wait=2)
        step(p + '_x_search_focus_history')
        listing(p + ' history')
        log('  history mentions para/amox:', bool(find(r'para')), bool(find(r'amox')))
    guard(history, 'history')
    # reminders: add dose
    def addDose():
        nav('Reminders'); time.sleep(2)
        tapxy(957, 1820, wait=3)
        step(p + '_x_add_dose_form', scroll=2)
        listing(p + ' add dose form')
        fill_all(['Paracetamol', '500'])
        step(p + '_x_add_dose_filled', scroll=1)
        for pat in (r'^(Save|Add|Done|Confirm|Create)', r'Save|Add|\u062d\u0641\u0638|\u0625\u0636\u0627\u0641\u0629'):
            if tap_any(pat, wait=4):
                break
        step(p + '_x_add_dose_after_save', scroll=1)
        nav('Reminders'); time.sleep(2)
        step(p + '_x_reminders_after')
    guard(addDose, 'addDose')
    # interactions
    def inter():
        home()
        for _ in range(3):
            swipe_up(0.5)
        tap(r'^Interactions', wait=4)
        step(p + '_x_inter', scroll=1)
        listing(p + ' inter')
        fill_all(['warfarin', 'aspirin'])
        step(p + '_x_inter_filled')
        tap_any(r'Check|Analy|Calculate|Compare|Add|Search|\u0641\u062d\u0635', wait=6)
        step(p + '_x_inter_result', scroll=2)
        key(4); time.sleep(1.5)
    guard(inter, 'inter')
    # dose calc
    def dosecalc():
        home()
        for _ in range(3):
            swipe_up(0.5)
        tap(r'^Dose calc', wait=4)
        step(p + '_x_dosecalc', scroll=1)
        listing(p + ' dosecalc')
        fill_all(['20', '15', '60'])
        tap_any(r'Calculate|Compute|Result|Get|\u0627\u062d\u0633\u0628', wait=5)
        step(p + '_x_dosecalc_result', scroll=2)
        key(4); time.sleep(1.5)
    guard(dosecalc, 'dosecalc')
    # settings toggles
    def settings():
        nav('Settings'); time.sleep(2)
        for label in ['Dark', 'Glass', 'Silk', 'Light', 'Standard', 'Mesh']:
            if tap(r'^' + label + '$', wait=2):
                step('%s_x_set_%s' % (p, label))
        swipe_up(0.5); swipe_up(0.5)
        step(p + '_x_settings_bottom', scroll=2)
        listing(p + ' settings bottom')
    guard(settings, 'settings')
    # alternatives / lookalike / storage with a query
    def alt():
        for label in ['Alternatives', 'Look-alike', 'Storage']:
            home()
            for _ in range(3):
                swipe_up(0.5)
            if tap(r'^' + label, wait=4):
                fill_all(['panadol'])
                tap_any(r'Search|Find|Check|Go|\u0628\u062d\u062b', wait=5)
                step('%s_x_%s_q' % (p, re.sub(r'\W', '', label)), scroll=1)
                key(4); time.sleep(1.5)
    guard(alt, 'alt')
    # rotate
    def rot():
        adb('shell', 'settings', 'put', 'system', 'accelerometer_rotation', '0')
        adb('shell', 'settings', 'put', 'system', 'user_rotation', '1'); time.sleep(3)
        home(); step(p + '_x_landscape')
        adb('shell', 'settings', 'put', 'system', 'user_rotation', '0'); time.sleep(3)
    guard(rot, 'rot')

adb('shell', 'settings', 'put', 'global', 'window_animation_scale', '0')
adb('shell', 'pm', 'clear', PKG); time.sleep(2)
if launch():
    step('login_screen')
    if MODE == 'guest':
        guard(lambda: tap(r'Continue as Guest', wait=6), 'guest')
    else:
        guard(lambda: login(CRED[0], CRED[1]), 'login')
        for _ in range(10):
            if not find(r'Sign In to ypharma'):
                break
            time.sleep(2)
    tour(MODE)
    guard(lambda: extras(MODE), 'extras')
else:
    log('!! login screen never appeared')
open(OUT + '/crash.txt', 'w').write(adb('logcat', '-d', '-s', 'AndroidRuntime:E'))
open(OUT + '/logcat_ypharma.txt', 'w').write(adb('logcat', '-d', '-t', '3000'))
log('DONE')
