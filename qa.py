# ---------------- suite b131c: DM header frame from the second account ----------------
# Run 150 proved the Talk half from the second account and reached the DM inbox, but its row finder
# only accepted nodes marked clickable, and a Compose list row is not, so no header frame was taken.
# This suite only needs the second account: the ring-photo post already exists in the feed.
def suite_b131c():
    res = {}
    adb('shell', 'pm', 'clear', PKG); time.sleep(3)
    if not launch():
        log('!! launch failed'); return
    time.sleep(2)
    res['signin'] = bool(find(r'Sign In to ypharma|name@example\.com'))
    if not login_qa():
        log('!! viewer login failed'); return
    ensure(); time.sleep(2)
    nav('talk', wait=5); dismiss(); time.sleep(3)
    ns = step('b131c_talk_second')
    res['talk_sees_post'] = bool(find(r'Ring avatar proof', ns=ns))
    log('  second account sees post:', res['talk_sees_post'])
    adb('shell', 'input', 'tap', '731', '172'); time.sleep(4)
    ns = step('b131c_dm_inbox')
    res['dm_inbox'] = 'Share a thought' not in ' | '.join(texts(ns))
    hit = find(r'^Avatar Proof$', ns=ns) or find(r'Avatar Proof', ns=ns)
    if hit:
        adb('shell', 'input', 'tap', str(hit['cx']), str(hit['cy'])); time.sleep(4)
        ns2 = step('b131c_dm_header')
        t2 = ' | '.join(texts(ns2))
        res['dm_header'] = bool(find(r'Type a message|Send a message|Avatar proof message', ns=ns2))
        log('  dm header:', res['dm_header'], '|', t2[:400])
    else:
        res['dm_header'] = False
        log('  [miss] no Avatar Proof node in the inbox')
    back_home()
    save_logcat('b131c')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:600])

def _b131c_main():
    if SUITE in ('b131c',):
        guard(suite_b131c, 'b131c')
import atexit as _atexit_b131c
_atexit_b131c.register(_b131c_main)
# B131C_MARKER
# ---------------- suite b131b: ring-photo avatar proof, second account genuinely switched ----------------
# Fixes for run 149: (1) switch accounts with pm clear instead of the Settings sign-out tap and
# assert the sign-in screen, (2) verdicts read the node set the step already dumped, not a re-dump
# after a scroll, (3) the DM list is entered from the Talk header DM icon by its own bounds and the
# inbox screen is asserted before the header frame is taken.
B131B_POST = 'Ring avatar proof from the photo account.'

def _b131b_dm_tap():
    # 1080x2280 screen: the chat bubble in the Talk header is at about (731,172);
    # (856,172) is the search icon, which is what derailed run 149.
    adb('shell', 'input', 'tap', '731', '172'); time.sleep(4)

def suite_b131b():
    global QA_EMAIL, QA_PW
    res = {}
    em, pw = _photo_creds()
    if not em or not pw:
        log('!! no photo credentials'); return
    adb('shell', 'pm', 'clear', PKG); time.sleep(3)
    QA_EMAIL, QA_PW = em, pw
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! photo account login failed'); return
    ensure(); time.sleep(2)
    nav('talk', wait=5); dismiss(); time.sleep(2)
    step('b131b_photo_talk')
    res['composer'] = tap(r'Share a thought', wait=3)
    if res['composer']:
        fill_field_by_label(r'Share a thought', B131B_POST)
        key(4); time.sleep(1)
        tap(r'^Post$', wait=6); time.sleep(8)
    else:
        log('  [miss] composer row')
    ns = step('b131b_after_post')
    res['posted'] = bool(find(r'Ring avatar proof', ns=ns))
    log('  posted:', res['posted'])
    # real account switch: wipe app data, so the next login cannot be the photo account again
    adb('shell', 'pm', 'clear', PKG); time.sleep(3)
    if not launch():
        log('!! relaunch after pm clear failed'); return
    time.sleep(2)
    res['signin_after_clear'] = bool(find(r'Sign In to ypharma|name@example\.com'))
    step('b131b_signin_after_clear')
    log('  sign-in screen after clear:', res['signin_after_clear'])
    QA_EMAIL = os.environ.get('QA_EMAIL', '')
    QA_PW = os.environ.get('QA_PW', '')
    if not login_qa():
        log('!! second account login failed'); return
    ensure(); time.sleep(2)
    nav('talk', wait=5); dismiss(); time.sleep(3)
    ns = step('b131b_talk_second')
    res['talk_sees_post'] = bool(find(r'Ring avatar proof', ns=ns))
    log('  second account sees post:', res['talk_sees_post'])
    _b131b_dm_tap()
    ns = step('b131b_dm_inbox')
    t = ' | '.join(texts(ns))
    res['left_talk_feed'] = 'Share a thought' not in t
    log('  dm inbox reached:', res['left_talk_feed'], '|', t[:400])
    row = None
    for x in ns:
        if x['click'] and 300 < x['cy'] < 1900 and (x['text'] or x['desc']):
            row = x; break
    if row:
        adb('shell', 'input', 'tap', str(row['cx']), str(row['cy'])); time.sleep(4)
        ns2 = step('b131b_dm_header')
        t2 = ' | '.join(texts(ns2))
        res['dm_header'] = bool(find(r'Avatar Proof|Ring avatar proof|Message|Type a message', ns=ns2))
        log('  dm header:', res['dm_header'], '|', t2[:400])
    else:
        res['dm_header'] = False
        log('  [miss] no conversation row')
    back_home()
    save_logcat('b131b')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:800])

def _b131b_main():
    if SUITE in ('b131b',):
        guard(suite_b131b, 'b131b')
import atexit as _atexit_b131b
_atexit_b131b.register(_b131b_main)
# B131B_MARKER


# ---------------- suite b131: another person's uploaded photo in Talk and in the DM header ----------------
PHOTO_CRED_URL = 'https://ypharma.kineticegypt.com/qa-photo.txt'

def _photo_creds():
    try:
        with urllib.request.urlopen(PHOTO_CRED_URL, timeout=20) as r:
            parts = r.read().decode('utf8', 'ignore').split()
        if len(parts) >= 2:
            return parts[0], parts[1]
    except Exception as e:
        log('  creds fetch failed', repr(e))
    return '', ''

def _logout_to_signin():
    nav('Settings', wait=4); dismiss(); time.sleep(1)
    scroll_to_top(3)
    if tap_scroll(r'Sign out|Log out|\u062a\u0633\u062c\u064a\u0644 \u0627\u0644\u062e\u0631\u0648\u062c', wait=4):
        time.sleep(1.5)
        tap(r'Sign out|Log out|\u062a\u0633\u062c\u064a\u0644 \u0627\u0644\u062e\u0631\u0648\u062c|^Yes$|^Log out$|\u0645\u0648\u0627\u0641\u0642', wait=4)
        time.sleep(3)
        return True
    return False

def suite_b131():
    global QA_EMAIL, QA_PW
    res = {}
    if not launch():
        log('!! launch failed'); return
    em, pw = _photo_creds()
    if not em or not pw:
        log('!! no photo credentials from', PHOTO_CRED_URL); return
    QA_EMAIL, QA_PW = em, pw
    if not login_qa():
        log('!! photo account login failed'); return
    ensure(); time.sleep(2)
    nav('talk', wait=5); dismiss(); time.sleep(2)
    step('b131_photo_talk')
    if tap(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629', wait=3):
        fill_field_by_label(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629', 'Avatar proof post from the photo account.')
        key(4); time.sleep(1)
        step('b131_compose')
        tap(r'^Post$|^\u0646\u0634\u0631$', wait=6); time.sleep(7)
        step('b131_after_post', scroll=1)
        res['posted'] = bool(find(r'Avatar proof post'))
    else:
        res['posted'] = False
        log('  [miss] composer row')
    log('  posted:', res['posted'])
    if not _logout_to_signin():
        log('!! logout failed')
    time.sleep(2)
    QA_EMAIL = os.environ.get('QA_EMAIL', '')
    QA_PW = os.environ.get('QA_PW', '')
    if not login_qa():
        log('!! viewer login failed'); return
    ensure(); time.sleep(2)
    nav('talk', wait=5); dismiss(); time.sleep(3)
    ns = step('b131_talk', scroll=1)
    res['talk_sees_post'] = bool(find(r'Avatar proof post'))
    log('  talk sees post:', res['talk_sees_post'])
    for x, y in ((856, 169), (733, 169)):
        adb('shell', 'input', 'tap', str(x), str(y))
        time.sleep(3.5)
        ns2 = dump()
        if find(r'Edit account|Verify your account', ns=ns2) or find(r'For you', ns=ns2):
            key(4); time.sleep(2); continue
        step('b131_dm_inbox')
        rows = [r for r in ns2 if r['click'] and 260 < r['cy'] < 1900 and (r['text'] or r['desc'])]
        if rows:
            adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy']))
            time.sleep(4)
            step('b131_dm_header')
            res['dm_opened'] = True
        break
    back_home()
    save_logcat('b131')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:800])

def _b131_main():
    if SUITE in ('b131',):
        guard(suite_b131, 'b131')

# The suite block sits at the top of this file (the editor can only prepend), so the run is
# deferred to the end of the script, after the helper definitions and the SUITE value exist.
import atexit as _atexit
_atexit.register(_b131_main)

# B131_MARKER
import subprocess, base64, re, time, os, shlex, json, urllib.request

OUT = 'out'
os.makedirs(OUT, exist_ok=True)
PKG = 'com.ypharma.app'
n = 0
SUITE = os.environ.get('SUITE', 'all')
QA_EMAIL = os.environ.get('QA_EMAIL', '')
QA_PW = os.environ.get('QA_PW', '')
OTP_URL = 'https://ypharma.kineticegypt.com/qa-otp.txt'
REP = open(OUT + '/report.txt', 'w')
try:
    _vp = subprocess.run(['adb', 'shell', 'dumpsys', 'package', PKG], capture_output=True).stdout.decode('utf8', 'ignore')
    import re as _re
    _m = _re.search(r'versionCode=(\d+)', _vp); _n = _re.search(r'versionName=([^\s]+)', _vp)
    print('APP versionCode=%s versionName=%s' % (_m.group(1) if _m else '?', _n.group(1) if _n else '?'), flush=True)
except Exception as _e:
    print('APP version unknown', _e, flush=True)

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
    b = adb('exec-out', 'screencap', '-p', binary=True)
    open(f, 'wb').write(b)
    log('SHOT %02d_%s %d bytes' % (n, name, len(b)))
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

import xml.etree.ElementTree as ET

def texts(ns):
    return [(x['text'] or x['desc']) for x in ns if (x['text'] or x['desc'])]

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

def tap_scroll(pat, nth=0, wait=1.5, tries=12):
    for _ in range(tries):
        x = find(pat, nth=nth)
        if x:
            adb('shell', 'input', 'tap', str(x['cx']), str(x['cy'])); time.sleep(wait)
            return True
        swipe_up(0.25); time.sleep(1)
    log('  [tap miss]', pat)
    return False

def top():
    for _ in range(4):
        swipe_down(0.5); time.sleep(0.8)

def key(k):
    adb('shell', 'input', 'keyevent', str(k))

def swipe_up(dist=0.5):
    adb('shell', 'input', 'swipe', '540', '1700', '540', str(int(1700 - 1700 * dist)), '350'); time.sleep(1)

def swipe_down(dist=0.5):
    adb('shell', 'input', 'swipe', '540', '600', '540', str(int(600 + 1200 * dist)), '350'); time.sleep(1)

def scroll_to_end(name, max_swipes=8):
    """Swipe until the screen stops changing. A fixed swipe count can stop
    halfway down a long list, which left the Settings contrast check unprovable
    (defect 4 in run 107)."""
    prev = None
    for i in range(max_swipes):
        ns = dump()
        sig = ' | '.join(texts(ns))
        shot('%s_scroll%d' % (name, i + 1))
        log('   %s scroll%d texts:' % (name, i + 1), sig[:700])
        if prev is not None and sig == prev:
            log('   %s: reached the end after %d swipe(s)' % (name, i + 1))
            return ns
        prev = sig
        swipe_up(0.45)
    log('   %s: still changing after %d swipes' % (name, max_swipes))
    return dump()

def scroll_to_top(n=4):
    for _ in range(n):
        adb('shell', 'input', 'swipe', '540', '700', '540', '1900', '250'); time.sleep(0.6)
    time.sleep(0.8)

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

def keyboard_open():
    out = adb('shell', 'dumpsys', 'input_method', '|', 'grep', '-c', 'mInputShown=true').strip()
    return out != "0"

def dismiss_kb():
    # v14: ESC (111) does NOT close this AOSP keyboard reliably. BACK (4) closes
    # only the keyboard when it is open, so gate on mInputShown and verify.
    for _ in range(3):
        if not keyboard_open(): return True
        key(4); time.sleep(0.8)
    if keyboard_open():
        tapxy(360, 250); time.sleep(0.8)
    if keyboard_open():
        log('!! keyboard still open after dismiss attempts')
        return False
    return True

def clear_all():
    for _ in range(3):
        key(123)
        for _ in range(30):
            key(67)

def type_verified(s, tries=3):
    """Types ASCII text into the focused field and proves the field took it. The emulator
    sometimes drops or doubles chunks, which is how b124 searched for 'Ozempic you to ty ty'
    and got 'No results found'."""
    last = ''
    for _ in range(tries):
        clear_all()
        adb('shell', 'input', 'text', shlex.quote(s))
        time.sleep(1.6)
        last = ' | '.join(x['text'] or '' for x in dump())
        if s in last:
            return True
        time.sleep(1.0)
    log('  [type failed]', s, '|', last[:140])
    return False

def chunks(v, k=3):
    return [v[i:i+k] for i in range(0, len(v), k)]

def typ_slow(v):
    for c in chunks(v):
        adb('shell', 'input', 'text', shlex.quote(c.replace(' ', '%s')))
        time.sleep(0.35)

def pwlen():
    for x in dump():
        if x['text'] and set(x['text']) == {'•'}:
            return len(x['text'])
    return -1

def fg():
    o = adb('shell', 'dumpsys', 'window')
    m = re.search(r'mCurrentFocus=.*?(\S+)\}', o)
    return m.group(1) if m else '?'

NAVX = {'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972}
NAVY = 2054
def nav(name, wait=3):
    tapxy(NAVX[name], NAVY, wait=wait)

def home():
    if find(r'What are you looking for'):
        return True
    nav('Medicines', wait=2)
    if find(r'What are you looking for'):
        return True
    for _ in range(4):
        key(4); time.sleep(1.2)
        if find(r'What are you looking for'):
            return True
        if PKG not in fg():
            adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(6)
    return bool(find(r'What are you looking for'))

def ensure():
    if PKG not in fg():
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(6)
    return home()

_prev_ime = [None]

def ensure_ime():
    """Installs and selects the ADB keyboard IME once, from the runner itself, so Arabic can
    be typed through a broadcast. `adb shell input text` is ASCII-only.

    The ADBKeyboard APK targets a very old SDK, and Android 11 refuses to install it unless the
    low-target-sdk block is bypassed. Run 137 showed why that matters: without the flag the install
    failed, the IME was never selected, the Arabic broadcast typed nothing, and the step only logged
    the LatinIME it had found. Every step of the install is logged now so a failure says why."""
    try:
        o = adb('shell', 'settings', 'get', 'secure', 'default_input_method')
        if 'adbkeyboard' in (o or '').lower():
            return True
        if _prev_ime[0] is None:
            _prev_ime[0] = (o or '').strip()
        path = '/tmp/ADBKeyboard.apk'
        if not os.path.exists(path):
            import urllib.request
            urllib.request.urlretrieve('https://github.com/senzhk/ADBKeyBoard/raw/master/ADBKeyboard.apk', path)
        out = adb('install', '-r', '--bypass-low-target-sdk-block', path)
        log('  ime install:', (out or '').strip()[:160])
        listed = adb('shell', 'ime', 'list', '-s') or ''
        if 'com.android.adbkeyboard/.AdbIME' not in listed:
            log('  ime not listed after install:', listed.strip()[:160])
            return False
        adb('shell', 'ime', 'enable', 'com.android.adbkeyboard/.AdbIME')
        adb('shell', 'ime', 'set', 'com.android.adbkeyboard/.AdbIME')
        time.sleep(2)
        o = adb('shell', 'settings', 'get', 'secure', 'default_input_method')
        log('  ime:', (o or '').strip())
        return 'adbkeyboard' in (o or '').lower()
    except Exception as e:
        log('  [ime install failed]', e)
        return False

def restore_ime():
    """Puts the emulator's own keyboard back, so the Latin typing in later suites is unchanged."""
    try:
        if _prev_ime[0] and 'adbkeyboard' not in _prev_ime[0].lower():
            adb('shell', 'ime', 'set', _prev_ime[0])
            time.sleep(1.5)
    except Exception as e:
        log('  [ime restore failed]', e)

def type_unicode(s):
    """Types text the emulator's `input text` cannot send (Arabic, for one) through the
    ADBKeyboard IME, which the workflow installs and sets as the active keyboard."""
    adb('shell', 'am', 'broadcast', '-a', 'ADB_INPUT_TEXT', '--es', 'msg', s)
    time.sleep(1.2)

def launch():
    # A suite that leaves the app in Arabic used to make the next suite's launch
    # time out, because the home screen then reads Arabic and this check only knew
    # the English strings. Force-stop first so every suite starts from a clean
    # process, and accept the Arabic home, sign-in and guest strings.
    adb('shell', 'am', 'force-stop', PKG); time.sleep(1)
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
    # v11: first launch after pm clear janks for over a minute on the 2-core
    # software-GPU runner (observed 3.6-4.1s frames in ui1061); give it 3 minutes
    # and relaunch if the process died quietly.
    for i in range(60):
        if find(r'Sign In to ypharma|What are you looking for|Continue as Guest|عن ماذا تبحث|الأقسام المعتمدة|متابعة كزائر|تسجيل الدخول'):
            return True
        if i == 30 and PKG not in fg():
            log('  launch: app process gone at 45s, relaunching')
            adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
        time.sleep(3)
    return False

def fresh_guest():
    adb('shell', 'am', 'force-stop', PKG); time.sleep(1)
    adb('shell', 'pm', 'clear', PKG); time.sleep(2)
    if not launch():
        step('launch_fail')
        save_logcat('launch_fail')
        return False
    step('login_screen')
    tap(r'Continue as Guest', wait=6)
    time.sleep(3); dismiss(); ensure()
    return True

def type_in_search(q):
    ensure(); tapxy(540, 497, wait=3)
    ok = False
    for _ in range(3):
        ns = dump()
        fld = next((x for x in ns if 'EditText' in x['cls']), None)
        if fld:
            tapxy(fld['cx'], fld['cy'], wait=1)
        clear_all(); typ_slow(q); time.sleep(2.5)
        got = None
        for x in dump():
            if 'EditText' in x['cls']:
                got = x['text']
        log('  typed field =', repr(got), 'wanted', repr(q))
        if got and got.strip() == q:
            ok = True
            break
    log('  typed ok:', ok, q)
    time.sleep(2)
    return ok

# ---------- suite 1: 100 searches with the daily cap ON ----------
PRODUCTS = ["Isotretam", "Furazol", "Blincorest Co", "Abrilada PFS", "Luny Lip Gloss", "Bioglita Plus", "Lipinorm", "Medilyza", "Oilcard Cream", "Viacoram", "Robin Pro Cream", "Silden", "Dormovarin", "Eupifiban", "Optaminess", "Jonity Hair Oil", "Metoclop", "Rofendium", "Tamsocinate", "Bactroform", "Pressval plus", "Vetomikacin", "E-moxclav", "Relaxospasm", "Patra Foot Scrub", "Rescuerix", "Betnovate - N", "Mirfenacin", "Ellavem Cream", "Haskyal Gel", "Newscal Lotion", "Sertagynox", "Bigril", "Ergoconazol", "Ultomiris", "Jointcerein", "Nobcare", "Sidonacyrl", "ATP Plus", "Trivatracin", "Gluxia", "Trastuza", "Ecalta", "Snatchex", "Velaback Cream", "B TWO B spray", "Ebanza Cream", "Rontigrone", "Tamsumerican", "Fexon", "Bangulant", "Taglipt", "Aubagio", "Oxidazale", "Halo Illuminiser", "Wouncure", "Spectral Dnc-N", "Itracorale", "Amophage", "Tagobiotic", "Actosept AF", "Advochol", "Diclowad", "Spectone", "Novohal Cream", "Betasynergine", "Imipramine", "Rejumas Cream", "Nasostop", "Consoler Cream", "Pentaflex Cream", "Drakon Lip Balm", "Skncel Cream", "telangimax SERUM", "Vixaport", "Pharovit iron", "Aldekol DES FF", "Carmela Cream", "Renoxacare", "Panvilon Gel", "Vinobulin", "Bendax", "Nixprazole", "Veda Hair Oil", "Nestacoran", "Ceftrofect", "Yoyo Mascara", "Raghad Shampoo", "Halolan Cream", "Empappegoal Duo", "Dreplogar Lotion", "Trichocid", "Contramal", "Lava.Nanogens.S", "Hydroferrin", "Lobana Cream", "Xemapot Spray", "Ascovalta", "Alkanazole", "Dudomez"]

def type_instant(q):
    ensure(); tapxy(540, 497, wait=3)
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    if fld:
        tapxy(fld['cx'], fld['cy'], wait=1)
    clear_all()
    adb('shell', 'input', 'text', shlex.quote(q.replace(' ', '%s')))
    time.sleep(1)

def search_once(q, tag):
    type_instant(q)
    t0 = time.time()
    status = 'timeout'
    rows = 0
    for _ in range(24):
        ns = dump()
        if find(r'Daily Search Limit Reached|نفد رصيد الاستعلامات', ns=ns):
            status = 'blocked'
            break
        if find(r'No results found|لا توجد نتائج|No medicine matched', ns=ns):
            status = 'noresults'
            break
        c = [x for x in ns if x['click'] and 700 < x['cy'] < 2000]
        if c:
            status = 'results'
            rows = len(c)
            break
        time.sleep(0.5)
    el = time.time() - t0
    shot(tag)
    key(4); time.sleep(1.2)
    return status, el, rows

def suite_search100():
    results = []
    i = 0
    batch = 0
    while i < 100 and batch < 6:
        batch += 1
        log('#### batch', batch, '(fresh device state)')
        if not fresh_guest():
            log('!! fresh_guest failed'); break
        time.sleep(8)  # TierRemote fetch window
        for j in range(20):
            if i >= 100:
                break
            q = PRODUCTS[i]
            st, el, rows = search_once(q, 'b%d_%02d' % (batch, j + 1))
            results.append(dict(idx=i + 1, q=q, status=st, sec=round(el, 1), rows=rows, batch=batch))
            log('SEARCH %d/100 "%s" -> %s %.1fs rows~%d' % (i + 1, q, st, el, rows))
            i += 1
        if i < 100:
            st, el, rows = search_once('BlockProbe', 'b%d_block' % batch)
            log('BLOCK CHECK after 20 searches on batch %d: %s (%.1fs)' % (batch, st, el))
            step('b%d_blocked_state' % batch)
    json.dump(results, open(OUT + '/search100.json', 'w'), indent=1)
    ok = [r for r in results if r['status'] == 'results']
    log('SEARCH SUMMARY: %d searches, %d with results, %d noresults, %d blocked, %d timeout' % (
        len(results), len(ok),
        len([r for r in results if r['status'] == 'noresults']),
        len([r for r in results if r['status'] == 'blocked']),
        len([r for r in results if r['status'] == 'timeout'])))
    if ok:
        ts = sorted(r['sec'] for r in ok)
        log('SEARCH TIMING: min %.1f median %.1f max %.1f' % (ts[0], ts[len(ts)//2], ts[-1]))

# ---------- suite 2: register a new account, then talk ----------
def poll_otp(max_s=360):
    log('  polling OTP bridge', OTP_URL)
    t0 = time.time()
    while time.time() - t0 < max_s:
        try:
            with urllib.request.urlopen(OTP_URL, timeout=10) as r:
                body = r.read().decode('utf8', 'ignore').strip()
            m = re.search(r'\b(\d{6})\b', body)
            if m:
                log('  OTP received via bridge')
                return m.group(1)
        except Exception as e:
            pass
        time.sleep(10)
    return None

def fill_field_by_label(labelpat, value, nth=0):
    ns = dump()
    lab = find(labelpat, ns=ns, nth=nth)
    if not lab:
        log('  [field miss]', labelpat)
        return False
    eds = [x for x in ns if 'EditText' in x['cls']]
    best = None
    for e in eds:
        if e['cy'] >= lab['cy'] - 30 and (best is None or abs(e['cy'] - lab['cy']) < abs(best['cy'] - lab['cy'])):
            best = e
    if not best and eds:
        best = eds[0]
    if not best:
        return False
    tapxy(best['cx'], best['cy'], wait=1)
    # v12: clear must be verified - an unverified clear is how "100000000233333"
    # happened (retry typed over leftover digits and client-side phone validation
    # then silently rejected the submit).
    for _c in range(3):
        clear_all(); time.sleep(0.4)
        ns_c = dump()
        cur = next((x for x in ns_c if 'EditText' in x['cls'] and abs(x['cy'] - best['cy']) < 60), None)
        if cur is None or not (cur['text'] or ''):
            break
        tapxy(best['cx'], best['cy'], wait=0.8)
    typ_slow(value); time.sleep(1)
    return True

def save_logcat(tag):
    out = adb('logcat', '-d')
    open('%s/logcat_%s.txt' % (OUT, tag), 'w').write(out)
    fatal = [l for l in out.splitlines() if 'AndroidRuntime' in l or 'FATAL' in l]
    log('  logcat %s: %d lines, %d fatal-ish' % (tag, len(out.splitlines()), len(fatal)))
    for l in fatal[:25]:
        log('  LC', l[:200])

def suite_register():
    adb('shell', 'am', 'force-stop', PKG); time.sleep(1)
    adb('shell', 'pm', 'clear', PKG); time.sleep(2)
    adb('logcat', '-c')
    adb('shell', 'settings', 'put', 'system', 'screen_off_timeout', '1800000')
    adb('shell', 'svc', 'power', 'stayon', 'true')
    if not launch():
        log('!! launch failed'); return False
    step('reg_login_screen')
    if not tap(r'Create Account|إنشاء حساب جديد', wait=3):
        return False
    time.sleep(1)
    tap(r'User|مستخدم|مريض', wait=1)
    step('reg_form_top', scroll=1)
    ns = dump()
    eds = [x for x in ns if 'EditText' in x['cls']]
    log('  register EditTexts:', [(x['text'], x['cx'], x['cy']) for x in eds])
    # fill each field with locate -> fill -> verify -> retry
    FIELDS = [(r'name@example\.com', QA_EMAIL, 'email'),
              (r'^(Password|كلمة المرور)$', QA_PW, 'pw'),
              (r'^(Confirm|تأكيد كلمة)', QA_PW, 'confirm'),
              (r'Name in Arabic|الاسم بالعربي', 'QA Test', 'nameAr'),
              (r'Name in English|الاسم بالإنجليزي', 'QA Test', 'nameEn'),
              (r'Phone number|رقم الهاتف', '1000000002', 'phone')]
    oks = {}
    for lab, val, tag in FIELDS:
        ok = False
        for _attempt in range(3):
            if PKG not in fg():
                log('  [recover] app backgrounded, relaunching')
                adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(6)
                tap(r'Create Account|إنشاء حساب جديد', wait=3); time.sleep(1)
                tap(r'User|مستخدم|مريض', wait=1)
            for _s in range(4):
                if find(lab):
                    break
                swipe_up(0.25); time.sleep(0.8)
            if not fill_field_by_label(lab, val):
                continue
            key(111); time.sleep(0.6)
            ns2 = dump()
            eds2 = [x for x in ns2 if 'EditText' in x['cls']]
            if val == QA_PW:
                ok = any(set((x['text'] or '')) <= set('•') and len(x['text'] or '') == len(QA_PW) for x in eds2)
            else:
                ok = any((x['text'] or '') == val for x in eds2)
            if ok:
                break
            log('  [verify retry]', tag)
        oks[tag] = ok
    key(111); time.sleep(1)
    if PKG not in fg():
        log('  [recover] app backgrounded before submit, relaunching')
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(6)
        tap(r'Create Account|إنشاء حساب جديد', wait=3); time.sleep(1)
        tap(r'User|مستخدم|مريض', wait=1)
    step('reg_filled', scroll=1)
    log('  fills:', ' '.join('%s %s' % (k, v) for k, v in oks.items()))
    # v13: phone digits sometimes get appended after verification. Repair before submit.
    for _fix in range(3):
        ns_fix = dump()
        ph = next((x for x in ns_fix if 'EditText' in x['cls'] and (x['text'] or '').isdigit()), None)
        if ph and ph['text'] == '1000000002':
            break
        log('  [phone repair] field =', repr(ph['text'] if ph else None))
        lab = find(r'Phone number|\u0631\u0642\u0645 \u0627\u0644\u0647\u0627\u062a\u0641')
        if not lab:
            swipe_up(0.3); time.sleep(0.8)
            lab = find(r'Phone number|\u0631\u0642\u0645 \u0627\u0644\u0647\u0627\u062a\u0641')
        if not lab:
            break
        eds = [x for x in dump() if 'EditText' in x['cls'] and x['cy'] >= lab['cy'] - 30]
        if not eds:
            break
        eds.sort(key=lambda e: abs(e['cy'] - lab['cy']))
        tapxy(eds[0]['cx'], eds[0]['cy'], wait=1)
        clear_all(); time.sleep(0.5)
        still = next((x for x in dump() if 'EditText' in x['cls'] and (x['text'] or '').isdigit()), None)
        if still:
            log('  [phone repair] clear left', repr(still['text']))
        typ_slow('1000000002'); time.sleep(1)
        dismiss_kb()
    # submit
    # v10: the submit button ("Create Account"/"إنشاء وتفعيل الحساب") is off-screen below
    # "Remember me" and shares its text with the header tab. Scroll until the SECOND
    # exact match (or a lone match low on the screen) appears, then tap its center.
    dismiss_kb(); time.sleep(0.5)  # v14: verified keyboard close
    submitted = False
    for _ in range(10):
        dismiss_kb()
        ns_sub = dump()
        btns = [x for x in ns_sub if re.search(r'^(Create Account|إنشاء وتفعيل الحساب)$', x['text'] or '', re.I)]
        if len(btns) >= 2:
            tapxy(btns[-1]['cx'], btns[-1]['cy'], wait=8); submitted = True; break
        if len(btns) == 1 and btns[0]['cy'] > 800:
            tapxy(btns[0]['cx'], btns[0]['cy'], wait=8); submitted = True; break
        swipe_up(0.3); time.sleep(1.2)
    if not submitted:
        # v13 fallback: the button sits below "Remember me"; tap just under it.
        rm = find(r'Remember me')
        if rm:
            dismiss_kb()
            log('  [submit fallback] tapping below Remember me')
            tapxy(rm['cx'], min(rm['cy'] + 280, 2200), wait=8); submitted = True
        else:
            log('!! submit button never found after scrolls')
    # v12: if we are still on the form after the tap, the app rejected the submit -
    # capture the visible error text and the phone field content for diagnosis.
    time.sleep(4)
    ns_chk = dump()
    if find(r'Phone number|رقم الهاتف', ns=ns_chk) and find(r'^(Create Account|إنشاء وتفعيل الحساب)$', ns=ns_chk):
        phone_ed = [x['text'] for x in ns_chk if 'EditText' in x['cls']]
        log('!! submit rejected - still on form; field contents:', phone_ed)
        step('reg_submit_rejected')
    time.sleep(6)
    step('reg_after_submit')
    save_logcat('after_submit')
    ns = dump()
    if find(r'already registered|already in use|مسجل|موجود بالفعل', ns=ns):
        log('  account already registered; falling back to login')
        return login_qa()
    if find(r'Verify|تأكيد|code|كود', ns=ns):
        log('  OTP screen shown')
        step('reg_otp_screen')
        code = poll_otp()
        if not code:
            log('!! OTP never arrived')
            step('reg_otp_timeout')
            save_logcat('otp_timeout')
            return False
        ns = dump()
        fld = next((x for x in ns if 'EditText' in x['cls']), None)
        if fld:
            tapxy(fld['cx'], fld['cy'], wait=1)
            typ_slow(code); time.sleep(2)
        step('reg_otp_typed')
        tap(r'^Verify$|^تأكيد$', wait=8)
        time.sleep(6)
        step('reg_after_otp')
    for _ in range(10):
        if find(r'What are you looking for'):
            return True
        time.sleep(2)
    step('reg_end_state')
    save_logcat('end')
    log('  register end: home =', bool(find(r'What are you looking for')))
    return bool(find(r'What are you looking for'))

def login_qa():
    if not launch():
        return False
    if find(r'Syndicate|Phone number|رقم الهاتف'):
        tap(r'^Sign In$|تسجيل الدخول', wait=2)
    step('qa_login_screen')
    if find(r'What are you looking for'):
        log('  already signed in')
        return True
    for attempt in range(4):
        tap(r'name@example\.com|@', wait=1)
        clear_all(); typ_slow(QA_EMAIL); time.sleep(.8)
        tap(r'Enter your password|^•+$', wait=1)
        clear_all(); typ_slow(QA_PW); time.sleep(.8)
        L = pwlen()
        log('  pw dots', L, 'expected', len(QA_PW))
        if L == len(QA_PW):
            key(4); time.sleep(1)
            tap(r'Sign In to ypharma', wait=10)
            break
    for _ in range(10):
        if not find(r'Sign In to ypharma'):
            break
        time.sleep(2)
    time.sleep(3); dismiss(); ensure()
    return bool(find(r'What are you looking for'))

def suite_talk():
    if not login_qa():
        log('!! login failed'); return
    nav('talk', wait=4); dismiss()
    step('talk_home', scroll=2)
    ns = dump()
    log('  talk clickables:', [(x['text'] or x['desc'], x['cx'], x['cy']) for x in ns if x['click']][:40])
    # 52153863 proof: on the Latest feed, posts by OTHER users must not show
    # any delete affordance. Dump every node on the feed and grep for one.
    aff = [x for x in ns if re.search(r'\u062d\u0630\u0641|Delete|More options|\u22ee', (x['text'] or '') + ' ' + (x['desc'] or ''))]
    log('  latest feed delete-affordance:', [(x['text'], x['desc']) for x in aff] if aff else 'NONE (correct)')
    step('talk_latest_others', scroll=2)
    ns2 = dump()
    aff2 = [x for x in ns2 if re.search(r'\u062d\u0630\u0641|Delete|More options|\u22ee', (x['text'] or '') + ' ' + (x['desc'] or ''))]
    log('  latest feed delete-affordance scrolled:', [(x['text'], x['desc']) for x in aff2] if aff2 else 'NONE (correct)')
    # create post
    if tap(r'Write experience|اكتب تجربة', wait=3):
        step('talk_compose')
        fill_field_by_label(r'Drug name|اسم الدواء', 'Panadol')
        time.sleep(3)
        step('talk_compose_drug')
        # pick the suggestion, then make sure the dropdown really closed:
        # an open suggestion list swallows the taps meant for Title/Text.
        # (exclude EditText: the drug field itself contains 'Panadol')
        for _pick in range(3):
            ns = dump()
            hits = [x for x in ns if x['click'] and 'EditText' not in x['cls']
                    and x['text'] and re.search('panadol', x['text'], re.I)]
            if not hits:
                break
            tapxy(hits[0]['cx'], hits[0]['cy'], wait=2)
            key(4); time.sleep(1)
        fill_field_by_label(r'^Title$|العنوان', 'QA test post')
        fill_field_by_label(r'^Text$|النص', 'QA test post body. Will be removed.')
        key(4); time.sleep(1)
        # verify the title field really holds the value before submitting
        ns_v = dump()
        if not any('EditText' in x['cls'] and (x['text'] or '').find('QA test post') >= 0 for x in ns_v):
            log('  title empty after fill - retrying')
            fill_field_by_label(r'^Title$|العنوان', 'QA test post')
            fill_field_by_label(r'^Text$|النص', 'QA test post body. Will be removed.')
            key(4); time.sleep(1)
        step('talk_compose_filled')
        tap(r'^Post$|^نشر$', wait=6)
        time.sleep(6)
        # still on compose? the first Post tap may have hit the dropdown - retry
        if find(r'Write an experience|اكتب تجربة'):
            log('  still on compose after Post - retrying tap')
            tap(r'^Post$|^نشر$', wait=6)
            time.sleep(6)
        step('talk_after_post', scroll=1)
        log('  post visible:', bool(find(r'QA test post')), ' pending:', bool(find(r'Pending review|قيد المراجعة')))
    # like + comment on own post
    ns = dump()
    title = find(r'QA test post', ns=ns)
    if title:
        band = [x for x in ns if x['click'] and title['cy'] < x['cy'] < title['cy'] + 320]
        band.sort(key=lambda x: (x['cy'], x['cx']))
        log('  card action band:', [(x['text'], x['cx'], x['cy']) for x in band])
        if band:
            tapxy(band[0]['cx'], band[0]['cy'], wait=3)  # like
            step('talk_after_like')
            ns2 = dump()
            log('  like count texts:', [t for t in texts(ns2) if t.strip().isdigit()][:10])
            # comments row
            cm = [x for x in ns2 if x['click'] and title['cy'] < x['cy'] < title['cy'] + 320]
            cm.sort(key=lambda x: (x['cy'], x['cx']))
            if len(cm) >= 3:
                tapxy(cm[2]['cx'], cm[2]['cy'], wait=3)
                step('talk_comments_open')
                fill_field_by_label(r'Write a comment|اكتب تعليق', 'QA test comment')
                key(4); time.sleep(1)
                tap(r'^Send$|^إرسال$', wait=5)
                time.sleep(3)
                step('talk_after_comment', scroll=1)
                log('  comment visible:', bool(find(r'QA test comment')))
    # delete affordance check
    ns = dump()
    log('  delete affordance present:', bool(find(r'حذف|Delete', ns=ns)))
    # profile page on talk
    if tap(r'Profile|الملف|حسابي', wait=3):
        step('talk_profile', scroll=2)
    else:
        ns = dump()
        cands = [x for x in ns if x['click'] and x['cy'] < 400]
        log('  top clickables for profile:', [(x['text'], x['cx'], x['cy']) for x in cands])
        if cands:
            tapxy(cands[-1]['cx'], cands[-1]['cy'], wait=3)
            step('talk_profile_try', scroll=2)
    ns = dump()
    log('  profile texts:', ' | '.join(texts(ns))[:600])
    log('  my post on profile:', bool(find(r'QA test post', ns=ns)))

# ---------- suite 3: settings, backgrounds, themes ----------
def suite_settings():
    if not fresh_guest():
        log('!! fresh_guest failed'); return
    nav('Settings', wait=4); dismiss()
    step('set_top', scroll=1)
    swipe_up(0.5); time.sleep(1)
    top(); swipe_up(0.3); time.sleep(1)
    step('set_appearance')
    ns = dump()
    log('  appearance texts:', ' | '.join(texts(ns))[:700])
    # Style: GLASS / STANDARD
    for style in [r'^Standard$', r'^Glass$']:
        if tap_scroll(style, wait=3):
            step('set_style_' + style.strip('^$').lower())
    # Mode: Light / Dark / Auto
    for mode in [r'^Light|^فاتح$', r'^Dark|^داكن$', r'^Auto|^تلقائي$']:
        if tap_scroll(mode, wait=3):
            tag = re.sub(r'[^A-Za-z]', '', mode)
            step('set_mode_' + tag)
            nav('Medicines', wait=3); step('home_mode_' + tag, scroll=1)
            nav('Settings', wait=3); top(); swipe_up(0.45); time.sleep(1)
    # Background styles
    for bg in [r'^Mesh$', r'^Silk$', r'^Dots$', r'^Plain$']:
        if tap_scroll(bg, wait=3):
            tag = bg.strip('^$').lower()
            step('set_bg_' + tag)
            nav('Medicines', wait=3); step('home_bg_' + tag, scroll=1)
            nav('Settings', wait=3); top(); swipe_up(0.45); time.sleep(1)
    # accent colors: tap each swatch in the accent row
    ns = dump()
    acc = find(r'Accent Color|اللون المميز', ns=ns)
    if acc:
        sw = [x for x in ns if x['click'] and acc['cy'] < x['cy'] < acc['cy'] + 220]
        sw.sort(key=lambda x: x['cx'])
        log('  accent swatches:', [(x['cx'], x['cy']) for x in sw])
        for k, s in enumerate(sw[:6]):
            tapxy(s['cx'], s['cy'], wait=2)
            step('set_accent_%d' % k)
    # remaining buttons: scroll and probe
    for pat, tag in [(r'Open talk|فتح talk', 'opentalk'), (r'Blocked users|المستخدمون المحظورون', 'blocked'),
                     (r'Notifications >|الإشعارات >', 'notif'), (r'Allow notifications|السماح بالإشعارات', 'allownotif'),
                     (r'Show unverified|إظهار المحتوى غير الموثق', 'unverified')]:
        for _ in range(4):
            if find(pat):
                break
            swipe_up(0.5)
        if tap(pat, wait=3):
            step('set_btn_' + tag)
            key(4); time.sleep(1.5)
    step('set_end', scroll=2)


def open_row_by_text(q, tag):
    """Opens the first search result. The row text node's own centre kept landing back on the
    search field (taps at y 487-489 with the list still on screen), so this logs every match
    with its bounds and taps the centre of the largest box that sits below the search field."""
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    bottom = fld['b'][3] if fld else 0
    hits = [x for x in ns if q.lower() in (x['text'] or '').lower() and x['b'][1] >= bottom]
    if not hits:
        hits = [x for x in ns if q.lower() in (x['text'] or '').lower()]
    if not hits:
        log('  [no row text]', tag)
        return False
    for h in hits[:6]:
        log('  cand', h['text'][:20], h['b'], 'click' if h['click'] else '-')
    hits.sort(key=lambda x: -((x['b'][2] - x['b'][0]) * (x['b'][3] - x['b'][1])))
    t = hits[0]
    targets = [(t['cx'], t['cy'])]
    # the row card usually extends below the text: try a little lower as well
    targets.append((t['cx'], min(t['cy'] + 30, t['b'][3])))
    for (x, y) in targets:
        tapxy(x, y, wait=4)
        s2 = ' | '.join(z['text'] or '' for z in dump())
        if 'Drug details' in s2:
            log('  row opened at', x, y, 'box', t['b'])
            return True
        log('  [tap miss]', tag, x, y, '|', s2[:70])
    return False

def open_first_result(tag, tries=2):
    for _ in range(tries):
        ns = dump()
        c = [x for x in ns if x['click'] and 700 < x['cy'] < 2000]
        if not c:
            log('  [no result card]', tag)
            return False
        c.sort(key=lambda x: x['cy'])
        tapxy(c[0]['cx'], c[0]['cy'], wait=4)
        t = ' | '.join(x['text'] or '' for x in dump())
        # A tap that lands on the search field or an empty row leaves us on the list; only
        # report success when a detail screen actually opened.
        if 'Drug details' in t or '\u062a\u0641\u0627\u0635\u064a\u0644' in t or 'Prices' in t or 'Pharmacy prices' in t:
            return True
        log('  [result tap did not open]', tag, '|', t[:120])
        time.sleep(1.5)
    return False

def suite_ui1061():
    if not fresh_guest():
        log('!! fresh_guest failed'); return
    time.sleep(6)
    # View two drugs so the device-local Recents store has entries.
    for q in ('panadol', 'augmentin'):
        type_instant(q)
        time.sleep(3)
        if open_first_result(q):
            step('detail_' + q)
            key(4); time.sleep(2)
        key(4); time.sleep(2)
    # Blank search screen should now list recent searches and items.
    nav('Medicines', wait=3)
    tapxy(540, 497, wait=3)
    step('search_blank_recents', scroll=1)
    key(4); time.sleep(2)
    # Category browse should float the recently viewed items to the top.
    nav('Medicines', wait=3)
    tapxy(540, 497, wait=3)
    if tap(r'Human Medicines', wait=5):
        step('category_drugs', scroll=1)
        key(4); time.sleep(2)
    # Guest prompt on the two previously bare-failure settings screens.
    nav('Settings', wait=4); dismiss()
    step('settings_guest_top', scroll=1)
    if tap_scroll(r'Blocked users', wait=3):
        step('set_blocked_guest')
        key(4); time.sleep(2)
    nav('Settings', wait=4); dismiss()
    step('settings_guest_notif', scroll=1)
    if tap_scroll(r'^Notifications$', wait=3):
        step('set_notif_guest')
        key(4); time.sleep(2)
    # Guest community feed: as a guest every post is someone else's, so no
    # delete affordance may render on any card (52153863 proof).
    nav('talk', wait=4); dismiss()
    for tag, sc in (('guest_feed', 1), ('guest_feed_scrolled', 2)):
        step(tag, scroll=sc)
        ns = dump()
        aff = [x for x in ns if re.search(r'\u062d\u0630\u0641|Delete|More options|\u22ee', (x['text'] or '') + ' ' + (x['desc'] or ''))]
        log('  guest feed delete-affordance [' + tag + ']:', [(x['text'], x['desc']) for x in aff] if aff else 'NONE (correct)')
        cards = [x for x in ns if x['click'] and (x['text'] or '')][:12]
        log('  guest feed clickable sample [' + tag + ']:', [(x['text'], x['desc']) for x in cards])

def walk_b110(tag):
    """One pass over every screen and control. Prints the visible texts of each
    screen so a defect can be pinned to a label, not only to a picture."""
    p = lambda n: 'w_%s_%s' % (tag, n)
    bar_tap('Medicines', wait=4); dismiss()
    step(p('home'))
    # search -> results -> detail
    if tap(r'What are you looking for|Trade name', wait=2):
        type_instant('panadol'); time.sleep(4)
        # a swipe over the open keyboard types into the field (run 109 searched
        # 'panadol to'), so close it before scrolling
        dismiss_kb(); time.sleep(1)
        step(p('search_results'), scroll=1)
        if open_first_result('panadol'):
            step(p('detail'), scroll=1)
            key(4); time.sleep(2)
    dismiss_kb()
    key(4); time.sleep(2)
    # the four EDA categories
    for pat, nm in ((r'Human Medications', 'cat_human'), (r'Cosmetics & Personal', 'cat_cosmetics'),
                    (r'Biocides', 'cat_biocides'), (r'Biological Products', 'cat_biological')):
        bar_tap('Medicines', wait=4)
        if tap_scroll(pat, wait=5):
            step(p(nm), scroll=1)
            key(4); time.sleep(2)
    # quick tools
    for pat, nm in ((r'Dose calc', 'tool_dose'), (r'Interactions', 'tool_interactions')):
        bar_tap('Medicines', wait=3)
        if tap_scroll(pat, wait=4):
            step(p(nm), scroll=1)
            key(4); time.sleep(2)
    # every other tab
    for tab, nm in (('Reminders', 'reminders'), ('talk', 'talk'), ('Notifications', 'notifications')):
        bar_tap(tab, wait=5); dismiss()
        step(p(nm), scroll=1)
    # settings and the account screen behind it
    bar_tap('Settings', wait=5); dismiss()
    step(p('settings'), scroll=2)
    # defect 4: the long Settings list has to be read to the very bottom, so
    # swipe until the screen stops moving instead of a fixed count
    scroll_to_end(p('settings_end'), max_swipes=8)
    scroll_to_top(4)
    if tap_scroll(r'^(Account|Profile|My account|\u062d\u0633\u0627\u0628\u064a)$', wait=4):
        step(p('account'), scroll=1)
        # avatar set: header avatar on the profile, then the picker grid
        if tap(r'^(Edit|Edit profile|\u062a\u0639\u062f\u064a\u0644)$', wait=4):
            step(p('profile_edit'), scroll=3)
            if tap_scroll(r'Avatar|\u0627\u0644\u0635\u0648\u0631\u0629|Choose|\u0627\u062e\u062a\u0631|\u0627\u062e\u062a\u064a\u0627\u0631', wait=3):
                step(p('avatar_picker'))
                scroll_to_end(p('avatar_picker_end'), max_swipes=4)
                key(4); time.sleep(2)
            key(4); time.sleep(2)
        key(4); time.sleep(2)
    else:
        log('  [miss] account row in settings')
    bar_tap('Medicines', wait=3)

def suite_b110():
    """Full sweep: every screen and control at four representative theme combinations."""
    if not launch():
        log('!! launch failed'); return
    step('b110_login')
    if not login_qa():
        log('!! login failed'); return
    time.sleep(3)
    # run 109 proved four sweeps do not fit in the runner's time budget; two
    # representative ones (standard light, glass dark) leave room for the whole walk
    THEMES = [(0, 0, 0, 0), (1, 1, 0, 0)]
    for (st, md, bg, ac) in THEMES:
        tag = 'st%d_m%d_bg%d' % (st, md, bg)
        if not set_appearance(st, md, bg, ac):
            log('!! prefs not written for', tag); continue
        relaunch(wait=9)
        log('-- sweep', tag)
        walk_b110(tag)
    save_logcat('b110')

# ---------- main ----------
adb('shell', 'settings', 'put', 'global', 'window_animation_scale', '0')

def quota_card(tag):
    ns = dump()
    card = [t for t in texts(ns) if re.search(r"\d+\s*/\s*\d+\s*left|متبقي", t)]
    log("  QUOTA CARD [" + tag + "]:", card if card else "(not visible)")
    return card

def suite_quota50():
    if not fresh_guest():
        log('!! fresh_guest failed'); return
    nav('Settings', wait=4); dismiss()
    step('quota_top', scroll=1)
    quota_card('before')
    nav('Medicines', wait=3)
    status, el, rows = search_once('panadol', 'quota_search1')
    log('  search panadol:', status, rows, 'rows in', round(el, 1), 's')
    nav('Settings', wait=4); dismiss()
    step('quota_after', scroll=1)
    quota_card('after 1 search')

if SUITE in ('quota50', 'all'):
    guard(suite_quota50, 'quota50')
if SUITE in ('search100', 'all'):
    guard(suite_search100, 'search100')
if SUITE in ('regtalk', 'register', 'all'):
    guard(suite_register, 'register')
if SUITE in ('regtalk', 'talk', 'all'):
    guard(suite_talk, 'talk')
if SUITE in ('ui1061', 'all'):
    guard(suite_ui1061, 'ui1061')
if SUITE in ('settings', 'all'):
    guard(suite_settings, 'settings')
open(OUT + '/crash.txt', 'w').write(adb('logcat', '-d', '-s', 'AndroidRuntime:E'))
open(OUT + '/logcat_ypharma.txt', 'w').write(adb('logcat', '-d', '-t', '3000'))
log('DONE')

def suite_signup_shot():
    """Screenshots of the registration form, to prove the new handle field is there."""
    adb('shell', 'am', 'force-stop', PKG); time.sleep(1)
    adb('shell', 'pm', 'clear', PKG); time.sleep(2)
    adb('shell', 'settings', 'put', 'system', 'screen_off_timeout', '1800000')
    adb('shell', 'svc', 'power', 'stayon', 'true')
    if not launch():
        log('!! launch failed')
        save_logcat('signup_launch_fail')
        open(OUT + '/ps_launch_fail.txt', 'w').write(adb('shell', 'ps', '-A'))
        return
    step('signup_login_screen')
    if not tap(r'Create Account|إنشاء حساب', wait=3):
        log('  [signup] register entry not found'); return
    time.sleep(1)
    tap(r'User|مستخدم|مريض', wait=1)
    tapxy(670, 910, wait=1.2)
    step('signup_picked_user_face3')
    tap(r'Pharmacist|صيدلي', wait=1.5)
    step('signup_set_pharmacist')
    tapxy(670, 910, wait=1.2)
    step('signup_set_pharmacist_picked')
    tap(r'Doctor|طبيب', wait=1.5)
    step('signup_set_doctor')
    tap(r'User|مستخدم|مريض', wait=1)
    ns = step('signup_form_top', scroll=3)
    log('  signup EditTexts:', [(x['text'], x['cx'], x['cy']) for x in ns if 'EditText' in x['cls']])
    log('  handle label present:', bool(find(r'Handle|اسم المستخدم')))
    log('  handle hint present:', bool(find(r'ahmed\.pharm')))
    if fill_field_by_label(r'ahmed\.pharm|Handle|اسم المستخدم', 'qa.handle'):
        key(111); time.sleep(1)
        step('signup_handle_filled')
    # The avatar block now sits at the very bottom of the form, above the Create Account button.
    key(111); time.sleep(1)
    step('signup_form_bottom', scroll=9)


def suite_newui():
    """DM inbox, one thread and the profile Message button on the new build."""
    if not login_qa():
        log('!! login failed'); return
    nav('talk', wait=4); dismiss()
    ns = step('newui_talk_home')
    hdr = [x for x in ns if x['click'] and x['cy'] < 320]
    log('  header clickables:', [(x['text'] or x['desc'], x['cx'], x['cy']) for x in hdr])
    if hdr:
        cand = sorted(hdr, key=lambda x: -x['cx'])[0]
        log('  tapping header rightmost:', cand['cx'], cand['cy'])
        tapxy(cand['cx'], cand['cy'], wait=3)
    ns2 = step('newui_after_header_tap')
    log('  after-tap texts:', ' | '.join(texts(ns2))[:600])
    rows = [x for x in ns2 if x['click'] and x['cy'] > 300]
    log('  after-tap clickables:', [(x['text'] or x['desc'], x['cx'], x['cy']) for x in rows][:15])
    if rows:
        tapxy(rows[0]['cx'], rows[0]['cy'], wait=3)
        step('newui_thread')
        if fill_field_by_label(r'اكتب|Write|Message', 'QA emulator hello'):
            key(111); time.sleep(1)
            step('newui_thread_typed')
    key(4); time.sleep(1)
    key(4); time.sleep(2)
    ns3 = dump()
    author = find(r'QA3|QA Test', ns=ns3)
    if author:
        tapxy(author['cx'], author['cy'], wait=4)
        ns4 = step('newui_profile', scroll=1)
        log('  profile texts:', ' | '.join(texts(ns4))[:700])
        if tap(r'Message|رسالة', wait=3):
            step('newui_profile_message_thread')
    else:
        log('  no QA author name on the feed to open a profile from')


if SUITE in ('signup',):
    suite_signup_shot()
if SUITE in ('newui',):
    suite_newui()

_orig_newui = suite_newui


def suite_newui2():
    global QA_EMAIL
    if not login_qa():
        log('  login failed - registering a fresh account instead')
        QA_EMAIL = QA_EMAIL.replace('@', '+n%d@' % int(time.time()), 1)
        log('  register email:', QA_EMAIL)
        if not suite_register():
            log('!! register failed'); return
    _orig_newui()


if SUITE in ('newui2',):
    suite_newui2()


def suite_newui3():
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not ensure():
        log('!! not on home, aborting')
        return
    ns = dump()
    cands = [x for x in ns if x['click'] and 120 < x['cy'] < 460 and x['cx'] > 800]
    log('  header-right candidates:', [(c['cx'], c['cy'], (c['desc'] or c['text'])[:20]) for c in cands][:6])
    if cands:
        adb('shell', 'input', 'tap', str(cands[0]['cx']), str(cands[0]['cy']))
        time.sleep(3)
    step('dm_inbox')
    ns = dump()
    rows = [x for x in ns if x['click'] and 320 < x['cy'] < 1850 and (x['text'] or x['desc'])]
    log('  inbox rows:', [(r['cx'], r['cy'], (r['text'] or r['desc'])[:24]) for r in rows][:6])
    if rows:
        adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy']))
        time.sleep(3)
        step('dm_thread')
        f = find(r'Message|اكتب|رسالة')
        if f:
            adb('shell', 'input', 'tap', str(f['cx']), str(f['cy']))
            time.sleep(1.5)
            typ_slow('hello from qa')
            time.sleep(1)
            send = find(r'^Send$|إرسال')
            if send:
                adb('shell', 'input', 'tap', str(send['cx']), str(send['cy']))
                time.sleep(2.5)
            step('dm_thread_sent')
        else:
            log('  [miss] message field on thread')
        key(4); time.sleep(1.5)
    key(4); time.sleep(1.5)
    nav('talk', wait=3.5)
    step('talk_tab')
    nav('Settings', wait=3)
    step('settings_tab')
    if tap_scroll(r'الملف الشخصي|My profile|^Profile$'):
        step('profile_tab')
        if tap(r'^Message$|^رسالة$'):
            step('profile_message')
    else:
        log('  [miss] profile entry in settings')


if SUITE in ('newui3',):
    suite_newui3()


def suite_newui4():
    if not login_qa():
        log('!! login failed, aborting')
        return
    suite_newui3()


if SUITE in ('newui4',):
    suite_newui4()


def suite_newui5():
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not ensure():
        log('!! not on home, aborting')
        return
    nav('talk', wait=3.5)
    step('talk_tab')
    ns = dump()
    log('  talk clickables:', [(x['cx'], x['cy'], (x['text'] or x['desc'])[:20]) for x in ns if x['click']][:12])
    nav('Settings', wait=3)
    step('settings_tab')
    if tap_scroll(r'الملف الشخصي|My profile|^Profile$'):
        step('profile_tab')
        if tap(r'^Message$|^رسالة$', wait=2.5):
            step('profile_message')
    else:
        log('  [miss] profile row in settings')
    nav('Medicines', wait=2.5)
    ns = dump()
    cands = [x for x in ns if x['click'] and 120 < x['cy'] < 520 and x['cx'] > 700]
    log('  header-right:', [(c['cx'], c['cy'], (c['desc'] or c['text'])[:16]) for c in cands][:6])
    for c in cands[:3]:
        adb('shell', 'input', 'tap', str(c['cx']), str(c['cy']))
        time.sleep(2.5)
        tx = ' '.join(texts(dump()))
        log('  after tap', c['cx'], c['cy'], '->', tx[:120])
        if re.search(r'Messages|Message|رسالة|محادث|No messages|لا توجد', tx, re.I):
            break
    step('dm_inbox')


if SUITE in ('newui5',):
    suite_newui5()


def suite_newui6():
    if not login_qa():
        log('!! login failed, aborting')
        return
    suite_newui5()


if SUITE in ('newui6',):
    suite_newui6()


def suite_newui7():
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not login_qa():
        log('!! login failed, aborting')
        return
    if not ensure():
        log('!! not on home, aborting')
        return
    tapxy(733, 169, wait=3)
    step('dm_inbox')
    ns = dump()
    rows = [x for x in ns if x['click'] and 260 < x['cy'] < 1850 and (x['text'] or x['desc'])]
    log('  inbox rows:', [(r['cx'], r['cy'], (r['text'] or r['desc'])[:24]) for r in rows][:6])
    if rows:
        adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy']))
        time.sleep(3)
        step('dm_thread')
        f = find(r'Message|اكتب|رسالة')
        if f:
            adb('shell', 'input', 'tap', str(f['cx']), str(f['cy']))
            time.sleep(1.5)
            typ_slow('hello from qa')
            time.sleep(1)
            send = find(r'^Send$|إرسال')
            if send:
                adb('shell', 'input', 'tap', str(send['cx']), str(send['cy']))
                time.sleep(2.5)
            step('dm_thread_sent')
        else:
            log('  [miss] message field on thread')
    nav('Settings', wait=3)
    if tap(r'Open account settings|إعدادات الحساب', wait=3):
        step('account_settings')
        if tap(r'^Profile$|الملف الشخصي|^My profile$', wait=2.5):
            step('profile_tab')
            if tap(r'^Message$|^رسالة$', wait=2.5):
                step('profile_message')
    else:
        log('  [miss] open account settings')


if SUITE in ('newui7',):
    suite_newui7()


def suite_newui8():
    """Frames for the redesigned Talk home: three feed tabs, poll card,
    hashtag chips, and the bottom bar with Talk selected / not selected,
    plus the DM inbox and thread."""
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not login_qa():
        log('!! login failed, aborting')
        return
    if not ensure():
        log('!! not on home, aborting')
        return
    step('nav_talk_unselected')
    nav('talk', wait=4.5); dismiss()
    step('talk_for_you')
    ns = dump()
    log('  header clickables:', [(c['cx'], c['cy'], (c['text'] or c['desc'])[:20]) for c in ns if c['click'] and c['cy'] < 340][:20])
    log('  chip texts:', ' | '.join(texts(ns))[:700])
    for label, name in ((r'^تتابعهم$', 'talk_following'),
                        (r'^الأكثر تفاعلاً$', 'talk_trending'),
                        (r'^لك$', 'talk_back_foryou')):
        if tap(label, wait=4.5):
            step(name)
        else:
            log('  [miss] feed tab', label)
    # hashtag chip filter
    ns = dump()
    tag = [x for x in ns if x['click'] and re.search(r'صداع|باراسيتامول|برد|فيتامين', (x['text'] or '') + ' ' + (x['desc'] or ''))]
    log('  tag chips:', [(c['cx'], c['cy'], (c['text'] or c['desc'])[:20]) for c in tag][:6])
    if tag:
        tapxy(tag[0]['cx'], tag[0]['cy'], wait=4.5)
        step('talk_tag_filter')
        if tap(r'^الكل$', wait=4.5):
            step('talk_tag_all')
    else:
        log('  [miss] hashtag chip')
    # poll card: scroll a little so the whole card is on screen
    swipe_up(0.18); time.sleep(1.2)
    step('talk_poll_card')
    # DM inbox + thread from the header bubble
    nav('talk', wait=4); dismiss()
    ns = dump()
    cands = [x for x in ns if x['click'] and x['cy'] < 340 and x['cx'] > 600]
    cands.sort(key=lambda x: -x['cx'])
    log('  dm candidates:', [(c['cx'], c['cy'], (c['text'] or c['desc'])[:18]) for c in cands][:8])
    for c in cands[:5]:
        tapxy(c['cx'], c['cy'], wait=3.5)
        ns2 = dump()
        still = bool(find(r'الأكثر تفاعلاً', ns=ns2))
        log('  after header tap', c['cx'], c['cy'], 'feed still there:', still, '|', ' | '.join(texts(ns2))[:220])
        if not still:
            step('dm_inbox')
            ns3 = dump()
            rows = [x for x in ns3 if x['click'] and 260 < x['cy'] < 1900 and (x['text'] or x['desc'])]
            log('  inbox rows:', [(r['cx'], r['cy'], (r['text'] or r['desc'])[:24]) for r in rows][:6])
            if rows:
                adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy']))
                time.sleep(3.5)
                step('dm_thread')
            return
        key(4); time.sleep(2)
    log('  [miss] dm inbox route')


if SUITE in ('newui8',):
    suite_newui8()


def suite_newui10():
    """Talk home frames: bottom bar both states, three feed tabs, hashtag chips,
    poll card, DM inbox + thread, then the same home in Arabic."""
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not login_qa():
        log('!! login failed, aborting')
        return
    if not ensure():
        log('!! not on home, aborting')
        return
    step('nav_talk_unselected')
    nav('talk', wait=5); dismiss()
    step('talk_for_you')
    ns = dump()
    log('  header clickables:', [(c['cx'], c['cy'], (c['text'] or c['desc'])[:20]) for c in ns if c['click'] and c['cy'] < 340][:20])
    for label, name in ((r'^Following$', 'talk_following'),
                        (r'^Trending$', 'talk_trending'),
                        (r'^For you$', 'talk_back_foryou')):
        if tap(label, wait=5):
            step(name)
        else:
            log('  [miss] feed tab', label)
    ns = dump()
    chips = [x for x in ns if re.search(r'#', (x['text'] or '') + ' ' + (x['desc'] or ''))]
    log('  tag chips:', [(c['cx'], c['cy'], (c['text'] or c['desc'])[:20]) for c in chips][:8])
    hit = None
    for c in chips:
        if re.search(r'صداع|باراسيتامول', (c['text'] or '') + ' ' + (c['desc'] or '')):
            hit = c
            break
    if hit:
        adb('shell', 'input', 'tap', str(hit['cx']), str(hit['cy']))
        time.sleep(4)
        step('talk_tag_filter')
        if tap(r'^All$|^الكل$', wait=4):
            step('talk_tag_all')
    else:
        log('  [miss] hashtag chip')
    swipe_up(0.18); time.sleep(1.2)
    step('talk_poll_card')
    # DM inbox from the header, skipping the profile avatar
    nav('talk', wait=4); dismiss()
    for x, y in ((856, 169), (733, 169)):
        adb('shell', 'input', 'tap', str(x), str(y))
        time.sleep(3.5)
        ns2 = dump()
        txt = ' | '.join(texts(ns2))[:240]
        log('  after header tap', x, y, '|', txt)
        if find(r'Edit account|Verify your account', ns=ns2) or find(r'For you', ns=ns2):
            key(4); time.sleep(2)
            continue
        step('dm_inbox')
        rows = [x2 for x2 in ns2 if x2['click'] and 260 < x2['cy'] < 1900 and (x2['text'] or x2['desc'])]
        log('  inbox rows:', [(r['cx'], r['cy'], (r['text'] or r['desc'])[:24]) for r in rows][:6])
        if rows:
            adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy']))
            time.sleep(3.5)
            step('dm_thread')
        break
    # ---- Arabic pass ----
    nav('Settings', wait=3.5); dismiss()
    step('settings_top', scroll=1)
    for _ in range(6):
        if find(r'^Language$|^اللغة$'):
            break
        swipe_up(0.45); time.sleep(1.2)
    if tap(r'^Language$|^اللغة$', wait=3):
        step('settings_language')
        if tap(r'^العربية$', wait=4):
            time.sleep(3)
            step('settings_after_arabic')
        else:
            log('  [miss] Arabic option')
    else:
        log('  [miss] language row')
    nav('talk', wait=5); dismiss()
    step('ar_talk_for_you')
    ns = dump()
    log('  ar texts:', ' | '.join(texts(ns))[:500])
    for label, name in ((r'^تتابعهم$', 'ar_talk_following'),
                        (r'^الأكثر تفاعلاً$', 'ar_talk_trending'),
                        (r'^لك$', 'ar_talk_back_foryou')):
        if tap(label, wait=5):
            step(name)
        else:
            log('  [miss] ar feed tab', label)
    swipe_up(0.18); time.sleep(1.2)
    step('ar_talk_poll_card')
    nav('Medicines', wait=4)
    step('ar_nav_talk_unselected')


if SUITE in ('newui10',):
    suite_newui10()


def suite_newui11():
    """Frames of the Talk home in ARABIC (his app's language): header with the full
    logo, chips on one line, three tabs, poll card, tab bar both states, DM."""
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not login_qa():
        log('!! login failed, aborting')
        return
    if not ensure():
        log('!! not on home, aborting')
        return
    step('en_home')
    if tap(r'^ع$', wait=5):
        time.sleep(4)
        step('ar_home_unselected')
    else:
        log('  [miss] language toggle')
    if not tap(r'^توك$|^تالك$|^talk$', wait=5):
        log('  [miss] talk nav label, tapping the coordinate')
        tapxy(540, 2054, wait=5)
    dismiss()
    step('ar_talk_for_you')
    ns = dump()
    log('  header clickables:', [(c['cx'], c['cy'], (c['text'] or c['desc'])[:18]) for c in ns if c['click'] and c['cy'] < 340][:20])
    log('  texts:', ' | '.join(texts(ns))[:600])
    for label, name in ((r'تتابعهم', 'ar_talk_following'),
                        (r'الأكثر تفاعلاً', 'ar_talk_trending'),
                        (r'^لك$', 'ar_talk_back_foryou')):
        if tap(label, wait=5):
            step(name)
        else:
            log('  [miss] tab', label)
    ns = dump()
    chips = [x for x in ns if re.search(r'#', (x['text'] or '') + ' ' + (x['desc'] or ''))]
    log('  chips:', [(c['cx'], c['cy'], (c['text'] or c['desc'])[:22]) for c in chips][:8])
    hit = None
    for c in chips:
        if re.search(r'صداع|باراسيتامول', (c['text'] or '') + ' ' + (c['desc'] or '')):
            hit = c
            break
    if hit:
        adb('shell', 'input', 'tap', str(hit['cx']), str(hit['cy']))
        time.sleep(4)
        step('ar_talk_tag_filter')
        if tap(r'^الكل$', wait=4):
            step('ar_talk_tag_all')
    else:
        log('  [miss] chip')
    swipe_up(0.18); time.sleep(1.2)
    step('ar_talk_poll_card')
    swipe_up(0.30); time.sleep(1.2)
    step('ar_talk_poll_card2')
    # DM from the header: try each header icon, skip anything that is still the feed or profile
    for x, y in ((733, 169), (856, 169)):
        adb('shell', 'input', 'tap', str(x), str(y))
        time.sleep(3.5)
        ns2 = dump()
        txt = ' | '.join(texts(ns2))[:200]
        log('  after header tap', x, y, '|', txt)
        if find(r'الأكثر تفاعلاً|الملف الشخصي|Edit account', ns=ns2):
            key(4); time.sleep(2)
            continue
        step('ar_dm_inbox')
        rows = [x2 for x2 in ns2 if x2['click'] and 260 < x2['cy'] < 1900 and (x2['text'] or x2['desc'])]
        log('  inbox rows:', [(r['cx'], r['cy'], (r['text'] or r['desc'])[:22]) for r in rows][:6])
        if rows:
            adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy']))
            time.sleep(3.5)
            step('ar_dm_thread')
        break


if SUITE in ('newui11',):
    suite_newui11()

def suite_newui12():
    """Arabic frames by coordinate: language toggle, three tabs, chips, poll, DM."""
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not login_qa():
        log('!! login failed, aborting')
        return
    if not ensure():
        log('!! not on home, aborting')
        return
    step('en_home')
    tapxy(357, 71, wait=4)      # language toggle in the ypharma header
    time.sleep(3)
    step('ar_home_unselected')
    tapxy(540, 2054, wait=3)    # talk in the nav bar
    time.sleep(2)
    dismiss()
    step('ar_talk_lek')
    for x, name in ((196, 'ar_talk_following'), (327, 'ar_talk_trending'), (65, 'ar_talk_lek_back')):
        tapxy(x, 114, wait=3)
        step(name)
    tapxy(150, 229, wait=3)     # hashtag chip
    step('ar_talk_tag_filter')
    tapxy(35, 229, wait=3)      # the "all" chip
    step('ar_talk_tag_all')
    swipe_up(0.18); time.sleep(1.2)
    step('ar_talk_poll_card')
    adb('shell', 'input', 'tap', '733', '169')
    time.sleep(3.5)
    step('ar_dm_inbox')


if SUITE in ('newui12',):
    suite_newui12()

def suite_newui13():
    """Arabic frames. Coordinates are PIXELS (tapxy takes px), taken off the 1080x2280 frames."""
    NAVX.update({'Medicines': 108, 'Reminders': 324, 'talk': 540, 'Notifications': 756, 'Settings': 972})
    if not login_qa():
        log('!! login failed, aborting')
        return
    if not ensure():
        log('!! not on home, aborting')
        return
    step('en_home')
    if not tap(r'^ع$', wait=4):
        tapxy(982, 196, wait=4)
    time.sleep(3)
    step('ar_home')
    tapxy(540, 2054, wait=3)
    time.sleep(2)
    dismiss()
    step('ar_talk_1')
    for x, name in ((540, 'ar_talk_2'), (900, 'ar_talk_3'), (180, 'ar_talk_back')):
        tapxy(x, 314, wait=3)
        step(name)
    tapxy(332, 630, wait=3)
    step('ar_talk_tag_filter')
    tapxy(97, 630, wait=3)
    step('ar_talk_tag_all')
    swipe_up(0.18); time.sleep(1.2)
    step('ar_talk_poll_card')
    adb('shell', 'input', 'tap', '733', '169')
    time.sleep(3.5)
    step('ar_dm_inbox')


if SUITE in ('newui13',):
    suite_newui13()

def set_arabic():
    """Arabic without touching the language toggle: write the app's own pref.
    yp_settings / yp_language = arabic (I18n.kt, object AppSettings)."""
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
    time.sleep(8)
    adb('shell', 'am', 'force-stop', PKG); time.sleep(2)
    xml = ('<?xml version="1.0" encoding="utf-8" standalone="yes" ?>\n'
           '<map>\n    <string name="yp_language">arabic</string>\n</map>\n')
    with open('/tmp/yp_settings.xml', 'w') as f:
        f.write(xml)
    adb('push', '/tmp/yp_settings.xml', '/data/local/tmp/yp_settings.xml')
    d = '/data/data/%s/shared_prefs' % PKG
    f = d + '/yp_settings.xml'
    adb('shell', 'mkdir', '-p', d)
    out = adb('shell', 'cp', '/data/local/tmp/yp_settings.xml', f)
    uid = adb('shell', 'stat', '-c', '%u:%g', '/data/data/%s' % PKG).strip()
    if uid:
        adb('shell', 'chown', uid, f); adb('shell', 'chmod', '660', f); adb('shell', 'restorecon', f)
    got = adb('shell', 'cat', f)
    log('  prefs written:', ('yp_language' in got), out.strip()[:120])

def assert_arabic(tag):
    ns = dump()
    ar = [x for x in ns if re.search(r'[\u0600-\u06FF]', (x['text'] or '') + ' ' + (x['desc'] or ''))]
    if not ar:
        log('!! NOT ARABIC at', tag, '- aborting before any capture')
        shot('locale_check_failed')
        log('  texts:', ' | '.join(texts(ns))[:400])
        raise SystemExit(1)
    log('  arabic ok at', tag, ':', ' | '.join([(x['text'] or x['desc'])[:18] for x in ar][:6]))

def wait_arabic_app(tries=20):
    for _ in range(tries):
        if PKG in fg():
            return True
        time.sleep(2)
    return False

def suite_ardm():
    """Arabic inbox and thread. The locale is set through the pref, never a toggle tap.
    Sign in first in whatever language the app opens with, then switch the pref and
    relaunch: the login form placeholders are English-only, so signing in after the
    switch is what failed before."""
    if not login_qa():
        log('!! login failed, aborting'); return
    set_arabic()
    time.sleep(3)
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
    time.sleep(10)
    if not wait_arabic_app():
        log('!! app not in foreground after the language switch'); return
    time.sleep(6)
    assert_arabic('home')
    step('ar_home')
    # RTL: the bottom bar mirrors in Arabic, so left-to-right is Settings, Notifications, talk, Reminders, Medicines.
    NAVX.update({'Settings': 108, 'Notifications': 324, 'talk': 540, 'Reminders': 756, 'Medicines': 972})
    nav('talk', wait=4)
    time.sleep(3)
    dismiss()
    assert_arabic('talk')
    step('ar_talk')
    tapxy(350, 168, wait=4)
    time.sleep(3.5)
    assert_arabic('dm_inbox')
    ns = step('ar_dm_inbox')
    rows = [x for x in ns if x['click'] and x['cy'] > 320 and (x['text'] or x['desc'])]
    log('  inbox clickables:', [(x['text'] or x['desc'])[:24] for x in rows][:10])
    if rows:
        adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy']))
        time.sleep(4)
        assert_arabic('dm_thread')
        step('ar_dm_thread')
        step('ar_dm_thread_more', scroll=1)
    else:
        log('!! no conversation row to open')
    for _ in range(3):
        if PKG not in fg():
            break
        key(4); time.sleep(1.2)
    if PKG not in fg():
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(8)
    for nm in ('Settings', 'Notifications'):
        nav(nm, wait=4)
        time.sleep(2)
        dismiss()
        assert_arabic(nm)
        step('ar_' + nm.lower())
        step('ar_' + nm.lower() + '_more', scroll=1)

if SUITE in ('ardm',):
    suite_ardm()



# ---------- suite b105: build-105 regression frames ----------
def navtxt(pat, wait=4):
    for _try in range(2):
        if tap(pat, wait=wait):
            return True
        time.sleep(1.5)
    return False

def suite_b105():
    if not login_qa():
        log('!! login failed'); return
    BAR_SETTINGS = r'^Settings$|^الإعدادات$'
    BAR_NOTIF = r'^Notifications$|^الإشعارات$'
    BAR_TALK = r'^[Tt]alk$|^توك$|^نقاش$'
    BAR_HOME = r'^Medicines$|^الأدوية$'
    # 1. Talk: drawn avatars (header/composer/posts), share-a-thought opens composer
    navtxt(BAR_TALK); dismiss()
    step('b105_talk_home', scroll=1)
    if tap(r'شارك فكرة|Share a thought', wait=3):
        step('b105_talk_composer_open')
        key(4); time.sleep(1.5)
    else:
        log('  share-a-thought row not found')
    # 2. Settings: avatar card (drawn, no letter) + plan expiry row; card opens Profile
    navtxt(BAR_SETTINGS); dismiss()
    step('b105_settings_top', scroll=2)
    ns0 = dump()
    log('  tier row present:', bool(find(r'Free \(50\)|PRO|منتهي|expires|Expires|ينتهي', ns=ns0)))
    # the account card sits at the very top; scroll back up before tapping it
    for _ in range(3):
        adb('shell', 'input', 'swipe', '540', '700', '540', '1900', '250'); time.sleep(0.8)
    time.sleep(1)
    opened = tap(r'حسابي|My account|الملف|Profile|Dr\. QA Test|moatazyounes96', wait=3)
    if not opened:
        tapxy(540, 470, wait=3)
        opened = True
    if opened:
        step('b105_profile_from_settings', scroll=1)
        log('  profile reached:', bool(find(r'Edit|تعديل|Helpful|مفيد|Posts|منشورات')))
        key(4); time.sleep(2)
    # 3. Support page: InstaPay only, no Patreon
    navtxt(BAR_SETTINGS); dismiss()
    for _ in range(3):
        adb('shell', 'input', 'swipe', '540', '700', '540', '1900', '250'); time.sleep(0.8)
    found = tap(r'دعم التطبيق|SUPPORT THE APP', wait=3)
    if not found:
        found = tap_scroll(r'دعم التطبيق|SUPPORT THE APP|فتح صفحة الدعم|Open support page', wait=3)
    if found:
        step('b105_support', scroll=1)
        ns = dump()
        bad = [t for t in texts(ns) if 'atreon' in t]
        log('  patreon mentions on support page:', bad if bad else 'NONE (correct)')
        log('  instapay present:', bool(find(r'InstaPay|انستاباي|إنستاباي', ns=ns)))
        key(4); time.sleep(2)
    else:
        log('  support card not found')
    # 4. Notifications: bottom-bar navigation works; update notification opens Updates
    navtxt(BAR_HOME)
    navtxt(BAR_NOTIF); dismiss()
    step('b105_notifications', scroll=1)
    log('  notif screen reached:', bool(find(r'الإشعارات|Notifications|لا توجد إشعارات|No notifications')))
    if tap(r'تحديث|إصدار|New update|Version', wait=3):
        time.sleep(2)
        step('b105_update_tap')
        ns = dump()
        on_upd = bool(find(r'التحديثات|Updates', ns=ns)) and 'ypharma' in fg()
        log('  on updates page:', on_upd)
        log('  after update tap texts:', ' | '.join(texts(ns))[:300])
    else:
        log('  no update notification row found')

if SUITE in ('b105',):
    guard(suite_b105, 'b105')


# ---------- suite b106: drug detail, reminders, DM, notifications, settings depth ----------
def back_to_app():
    for _ in range(3):
        if PKG not in fg():
            adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(6)
            return
        key(4); time.sleep(1.2)

def try_taps(pats, label, wait=3):
    if isinstance(pats, str):
        pats = [pats]
    for p in pats:
        if tap(p, wait=wait):
            log('  tapped', label, 'via', p)
            return True
    log('  [no tap]', label, pats)
    return False

def suite_b106_drug():
    if not ensure():
        log('!! not on home'); return
    q = 'Panadol'
    type_in_search(q)
    time.sleep(2)
    ns = dump()
    if find(r'Daily Search Limit Reached|نفد رصيد', ns=ns):
        log('!! daily search limit reached, cannot test drug detail')
        step('b106_search_blocked')
        return
    rows = [x for x in ns if x['click'] and x['cy'] > 700]
    log('  result rows:', len(rows))
    if not rows:
        step('b106_search_noresults')
        return
    adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy'])); time.sleep(4)
    ns = step('b106_drug_detail', scroll=2)
    log('  detail has price:', bool(find(r'ج\.م|EGP|LE|جنيه|price|السعر', ns=ns)))
    subs = [((r'البدائل|Alternatives|بدائل'), 'alternatives'),
            ((r'التفاعلات|Interactions|تفاعلات'), 'interactions'),
            ((r'حاسبة|Calculator|الجرعة|Dose'), 'calculator'),
            ((r'التجارب|Experiences|تجارب|Talk'), 'drug_talk')]
    for pats, label in subs:
        if try_taps(pats, label):
            time.sleep(3)
            step('b106_drug_' + label, scroll=1)
            back_to_app(); time.sleep(2)
        else:
            # the control may be further down the page
            if tap_scroll(pats[0], wait=3):
                log('  tapped', label, 'after scroll')
                time.sleep(3)
                step('b106_drug_' + label, scroll=1)
                back_to_app(); time.sleep(2)
    back_to_app()
    ensure()

def suite_b106_reminders():
    nav('Reminders', wait=4); dismiss()
    ns = step('b106_reminders', scroll=2)
    log('  reminders screen ok:', bool(find(r'التذكيرات|Reminders|لا توجد|No plans|دواء', ns=ns)))
    added = False
    for p in (r'إضافة|Add|\+', r'^\+$'):
        if tap(p, wait=3):
            added = True; break
    if not added:
        for (x, y) in ((980, 1900), (540, 1900), (990, 320)):
            adb('shell', 'input', 'tap', str(x), str(y)); time.sleep(3)
            if find(r'الدواء|Medicine|الاسم|Name|الجرعة|Dose'):
                added = True; break
    if added:
        ns = step('b106_reminder_add', scroll=2)
        log('  add-plan form fields:', [(x['text'] or x['desc'])[:30] for x in ns if 'EditText' in x['cls']])
        back_to_app()
    else:
        log('  add-plan control not found')
    subs = [((r'الإعدادات|Settings|إعدادات التذكير'), 'reminder_settings'),
            ((r'البطارية|Battery'), 'battery_guide'),
            ((r'السجل|History|الالتزام|Adherence'), 'adherence')]
    for pats, label in subs:
        if tap_scroll(pats[0], wait=3):
            time.sleep(3)
            step('b106_' + label, scroll=1)
            back_to_app()
    ensure()

def suite_b106_dm():
    nav('talk', wait=4); dismiss()
    ns = step('b106_talk_home2', scroll=1)
    opened = False
    for (x, y) in ((350, 168), (990, 168), (540, 168)):
        adb('shell', 'input', 'tap', str(x), str(y)); time.sleep(4)
        if find(r'المحادثات|Messages|Chats|لا توجد|No conversations|اكتب'):
            opened = True; break
    if not opened:
        log('  DM entry not found'); back_to_app(); return
    ns = step('b106_dm_inbox', scroll=1)
    rows = [x for x in ns if x['click'] and x['cy'] > 320 and (x['text'] or x['desc'])]
    log('  inbox rows:', [(x['text'] or x['desc'])[:24] for x in rows][:8])
    if rows:
        adb('shell', 'input', 'tap', str(rows[0]['cx']), str(rows[0]['cy'])); time.sleep(4)
        ns = step('b106_dm_thread', scroll=1)
        eds = [x for x in ns if 'EditText' in x['cls']]
        log('  thread composer fields:', len(eds))
        if eds:
            # type but DO NOT send: sending would message a real person from the QA account
            tapxy(eds[0]['cx'], eds[0]['cy'], wait=1)
            typ_slow('qa draft'); time.sleep(1.5)
            step('b106_dm_thread_typed')
            clear_all(); dismiss_kb()
        back_to_app()
    else:
        log('  no conversation rows')
        back_to_app()
    ensure()

def suite_b106_notif():
    nav('Notifications', wait=4); dismiss()
    ns = step('b106_notifications', scroll=1)
    log('  notif rows:', len([x for x in ns if x['click'] and x['cy'] > 300]))
    # open the delete affordance and CANCEL the confirm dialog (no data deletes)
    deleted_flow = False
    for p in (r'حذف|Delete|مسح'):
        if tap(p, wait=3):
            deleted_flow = True; break
    if deleted_flow:
        ns = step('b106_notif_delete_dialog')
        log('  confirm dialog texts:', ' | '.join(texts(ns))[:300])
        if tap(r'إلغاء|Cancel|لا$', wait=2):
            log('  cancelled the delete (no data removed)')
        else:
            back_to_app()
    else:
        log('  no per-row delete affordance found')
    ns = dump()
    log('  unread badge visible:', bool(find(r'\d+', ns=ns)))
    back_to_app()
    ensure()

def suite_b106_settings():
    nav('Settings', wait=4); dismiss()
    step('b106_settings_full', scroll=9)
    subs = [((r'المحظور|Blocked'), 'blocked_users'),
            ((r'التخزين|Storage|المساحة'), 'storage'),
            ((r'السياسة|Privacy|الخصوصية|الشروط|Terms'), 'policy'),
            ((r'العروض|Offers'), 'offers')]
    for pats, label in subs:
        if tap_scroll(pats[0], wait=3):
            time.sleep(3)
            step('b106_' + label, scroll=1)
            back_to_app()
        else:
            log('  [miss]', label)
    # language: switch to Arabic through the pref, relaunch, confirm the whole UI follows, switch back
    try:
        set_arabic(); time.sleep(3)
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(10)
        ok_ar = wait_arabic_app()
        log('  arabic UI after switch:', ok_ar)
        if ok_ar:
            assert_arabic('post_switch_home')
            step('b106_ar_home')
        with open('/tmp/yp_settings_en.xml', 'w') as f:
            f.write('<?xml version="1.0" encoding="utf-8" standalone="yes" ?>\n<map>\n    <string name="yp_language">english</string>\n</map>\n')
        adb('push', '/tmp/yp_settings_en.xml', '/data/local/tmp/yp_settings_en.xml')
        adb('shell', 'run-as', PKG, 'cp', '/data/local/tmp/yp_settings_en.xml', 'shared_prefs/yp_settings.xml')
        adb('shell', 'am', 'force-stop', PKG); time.sleep(2)
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(10)
        step('b106_en_home_after_switch')
        log('  back to english:', bool(find(r'What are you looking for')))
    except Exception as e:
        log('!! language switch failed', repr(e))
    ensure()

def suite_b106():
    if not login_qa():
        log('!! login failed'); return
    guard(suite_b106_drug, 'drug')
    guard(suite_b106_reminders, 'reminders')
    guard(suite_b106_dm, 'dm')
    guard(suite_b106_notif, 'notif')
    guard(suite_b106_settings, 'settings')
    save_logcat('b106')

if SUITE in ('b106',):
    suite_b106()


# ---------- suite b107: the real update path (older build installed, newer release live) ----------
def notif_rows(ns):
    return [x for x in ns if x['click'] and 300 < x['cy'] < 1900 and (x['text'] or x['desc'])]

def suite_b107():
    """The device carries an OLDER published build while app_versions has a newer
    active row, so the update check has something real to find. Read-only: it opens
    the update affordance, follows it to the Updates page and starts the download."""
    if not launch():
        log('!! launch failed'); return
    time.sleep(3)
    ns = dump()
    log('  launch texts:', ' | '.join(texts(ns))[:300])
    step('b107_launch')
    if not login_qa():
        log('!! login failed'); return
    time.sleep(5); dismiss()
    ns = step('b107_home')
    log('  update-ish texts on home:', [t for t in texts(ns) if re.search(r'[Uu]pdate|\u062a\u062d\u062f\u064a\u062b|version', t)][:8])
    # notifications tab (fifth-tab bar: Notifications sits at x=756)
    nav('Notifications', wait=4); dismiss()
    ns = step('b107_notifications', scroll=1)
    log('  notif texts:', ' | '.join(texts(ns))[:400])
    row = None
    for x in notif_rows(ns):
        t = (x['text'] or '') + ' ' + (x['desc'] or '')
        if re.search(r'1\.0\.111|1\.0\.104|[Uu]pdate|\u062a\u062d\u062f\u064a\u062b', t):
            row = x; break
    if row:
        adb('shell', 'input', 'tap', str(row['cx']), str(row['cy'])); time.sleep(4)
        ns = step('b107_after_notif_tap', scroll=1)
        log('  after tap texts:', ' | '.join(texts(ns))[:400])
        log('  on updates page:', bool(find(r'[Uu]pdates|\u0627\u0644\u062a\u062d\u062f\u064a\u062b\u0627\u062a', ns=ns)))
        log('  newest listed first:', [t for t in texts(ns) if re.search(r'1\.0\.1\d\d', t)][:6])
        if tap(r'[Dd]ownload|\u062a\u0646\u0632\u064a\u0644|\u062a\u062d\u0645\u064a\u0644|[Uu]pdate now|\u062a\u062d\u062f\u064a\u062b', wait=4):
            time.sleep(10); step('b107_download_started')
            time.sleep(20); step('b107_download_later')
            log('  fg after download tap:', fg())
    else:
        log('!! no update notification row to follow')
    # also check the settings > updates entry
    nav('Settings', wait=4); dismiss()
    for _ in range(8):
        adb('shell', 'input', 'swipe', '540', '1700', '540', '600', '350'); time.sleep(0.8)
    step('b107_settings_bottom', scroll=2)
    if tap_scroll(r'[Uu]pdates|\u0627\u0644\u062a\u062d\u062f\u064a\u062b\u0627\u062a', wait=3):
        time.sleep(3)
        ns = step('b107_updates_from_settings', scroll=1)
        log('  updates page texts:', ' | '.join(texts(ns))[:400])
    save_logcat('b107')

if SUITE in ('b107',):
    guard(suite_b107, 'b107')

BAR_PATS = {
    'Medicines': r'^(Medicines|\u0627\u0644\u0623\u062f\u0648\u064a\u0629)$',
    'Reminders': r'^(Reminders|\u0627\u0644\u062a\u0646\u0628\u064a\u0647\u0627\u062a)$',
    'talk': r'^(talk|Talk|\u062a\u0648\u0643)$',
    'Notifications': r'^(Notifications|\u0627\u0644\u0625\u0634\u0639\u0627\u0631\u0627\u062a)$',
    'Settings': r'^(Settings|\u0627\u0644\u0625\u0639\u062f\u0627\u062f\u0627\u062a)$',
}

def bar_tap(name, wait=4):
    """Tap a bottom-bar tab by its label, not by a coordinate: the bar changed from four
    tabs to five and every hardcoded x was off by a tab."""
    pat = BAR_PATS.get(name)
    if pat:
        for _ in range(2):
            ns = dump()
            cands = [x for x in ns if re.search(pat, (x['text'] or '') + ' ' + (x['desc'] or '')) and x['cy'] > 1900]
            if cands:
                c = max(cands, key=lambda z: z['cy'])
                adb('shell', 'input', 'tap', str(c['cx']), str(c['cy'])); time.sleep(wait)
                return True
            time.sleep(1.5)
    if name in NAVX:
        tapxy(NAVX[name], NAVY, wait=wait)
        return True
    return False

def tap_row_with(pat, ns=None):
    """Tap the first node whose text matches, clickable or not: list rows are often
    clickable on a parent node, so requiring clickable missed every notification row."""
    ns = ns if ns is not None else dump()
    hits = [x for x in ns if re.search(pat, (x['text'] or '') + ' ' + (x['desc'] or '')) and x['cy'] > 250]
    if not hits:
        return None
    x = hits[0]
    adb('shell', 'input', 'tap', str(x['cx']), str(x['cy'])); time.sleep(4)
    return x

def suite_b108():
    """Build 112: a brand-new sign-in must show the catalog on the first try, with no
    database error card, on the home screen and on a category browse (the burst path)."""
    if not launch():
        log('!! launch failed'); return
    step('b108_login')
    if not login_qa():
        log('!! login failed'); return
    time.sleep(2)
    ns = step('b108_home_first_load')
    log('  FIRST-LOAD error card:', bool(find(r'Unable to load catalog|\u062a\u0639\u0630\u0631 \u062c\u0644\u0628', ns=ns)))
    log('  categories on screen:', bool(find(r'Human Medications|OFFICIAL EDA|\u0627\u0644\u0623\u062f\u0648\u064a\u0629 \u0627\u0644\u0628\u0634\u0631\u064a\u0629', ns=ns)))
    if tap(r'Human Medications|\u0627\u0644\u0623\u062f\u0648\u064a\u0629 \u0627\u0644\u0628\u0634\u0631\u064a\u0629', wait=5):
        ns = step('b108_category_browse', scroll=1)
        log('  CATEGORY error card:', bool(find(r'Unable to load catalog|\u062a\u0639\u0630\u0631 \u062c\u0644\u0628', ns=ns)))
        log('  category rows:', len([x for x in ns if x['click'] and x['cy'] > 600]))
        back_to_app()
    else:
        log('  category tile not found')
    # the update row must open the Updates page
    bar_tap('Notifications'); dismiss()
    ns = step('b108_notifications')
    row = tap_row_with(r'1\.0\.\d+', ns=ns)
    if row:
        log('  tapped row:', (row['text'] or '')[:40])
        ns = step('b108_after_row_tap', scroll=1)
        log('  on updates page:', bool(find(r'[Uu]pdates|\u0627\u0644\u062a\u062d\u062f\u064a\u062b\u0627\u062a', ns=ns)))
        log('  versions listed:', [t for t in texts(ns) if re.search(r'1\.0\.\d+', t)][:6])
        if tap(r'[Dd]ownload|\u062a\u0646\u0632\u064a\u0644|\u062a\u062d\u0645\u064a\u0644', wait=4):
            time.sleep(8); step('b108_download_started')
            time.sleep(15); step('b108_download_later')
    else:
        log('  no update row found')
    # settings bottom, then the language toggle, to confirm the deep cards still render
    bar_tap('Settings'); dismiss()
    step('b108_settings_bottom', scroll=9)
    save_logcat('b108')

if SUITE in ('b108',):
    guard(suite_b108, 'b108')


# ---------- suite b109: first-load check + every theme combination ----------
def set_appearance(style, mode, bg, accent, shape=0):
    xml = ('<?xml version=\'1.0\' encoding=\'utf-8\' standalone=\'yes\' ?>\n'
           '<map>\n'
           '    <int name="style" value="%d" />\n'
           '    <int name="mode" value="%d" />\n'
           '    <int name="bg" value="%d" />\n'
           '    <int name="shape" value="%d" />\n'
           '    <int name="accent" value="%d" />\n'
           '</map>\n') % (style, mode, bg, shape, accent)
    with open('/tmp/yp_appearance.xml', 'w') as f:
        f.write(xml)
    want = 'value="%d"' % accent
    adb('shell', 'am', 'force-stop', PKG)
    time.sleep(1.0)
    adb('push', '/tmp/yp_appearance.xml', '/data/local/tmp/yp_appearance.xml')
    # v11: run 101 showed run-as returning nothing on a fresh install, so the
    # whole matrix silently ran on the default theme. Write through root first
    # (the emulator is userdebug), keep run-as as a fallback, and log raw output
    # when both paths fail.
    d = '/data/data/%s/shared_prefs' % PKG
    f = d + '/yp_appearance.xml'
    adb('shell', 'mkdir', '-p', d)
    adb('shell', 'cp', '/data/local/tmp/yp_appearance.xml', f)
    uid = adb('shell', 'stat', '-c', '%u:%g', '/data/data/%s' % PKG).strip()
    if uid:
        adb('shell', 'chown', uid, f)
        adb('shell', 'chmod', '660', f)
        adb('shell', 'restorecon', f)
    # v12: the write always worked; the CHECK was wrong. It looked for the file
    # name inside the file, so every combination was skipped and run 101/104 ran
    # the whole matrix on the default theme. Check the XML keys instead.
    ok_xml = lambda g: ('name="style" value="%d"' % style) in g and ('name="accent" value="%d"' % accent) in g
    got_root = adb('shell', 'cat', f)
    if ok_xml(got_root):
        return True
    adb('shell', 'run-as', PKG, 'mkdir', '-p', 'shared_prefs')
    adb('shell', 'run-as', PKG, 'cp', '/data/local/tmp/yp_appearance.xml', 'shared_prefs/yp_appearance.xml')
    got = adb('shell', 'run-as', PKG, 'cat', 'shared_prefs/yp_appearance.xml')
    if ok_xml(got):
        return True
    log('   prefs debug root=%r runas=%r uid=%r who=%r' % (
        got_root[:120], got[:120], uid, adb('shell', 'id').strip()[:40]))
    return False

def relaunch(wait=7):
    adb('shell', 'am', 'force-stop', PKG); time.sleep(1.5)
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1')
    time.sleep(wait)

def suite_b109():
    """Every theme combination, on a fresh install, after the catalog retry fix."""
    if not launch():
        log('!! launch failed'); return
    step('b109_login')
    if not login_qa():
        log('!! login failed'); return
    time.sleep(2)
    ns = step('b109_home_first_load')
    log('  FIRST-LOAD error card:', bool(find(r'Unable to load catalog|\u062a\u0639\u0630\u0631 \u062c\u0644\u0628', ns=ns)))
    log('  categories present:', bool(find(r'Human Medications|OFFICIAL EDA', ns=ns)))
    STYLES = [0, 1]                      # standard, glass
    MODES = [0, 1, 2]                    # light, dark, auto
    BGS = [0, 1, 2, 3]                   # mesh, silk, plain, dots
    MATRIX = [(st, md, bg, 0) for st in STYLES for md in MODES for bg in BGS]
    MATRIX += [(0, 0, 0, a) for a in range(1, 6)] + [(1, 1, 3, a) for a in range(1, 6)]
    log('  combinations:', len(MATRIX))
    for (st, md, bg, ac) in MATRIX:
        tag = 'st%d_m%d_bg%d_ac%d' % (st, md, bg, ac)
        if not set_appearance(st, md, bg, ac):
            log('  !! prefs not written for', tag); continue
        relaunch()
        step('t_' + tag + '_home')
        if bar_tap('Settings', wait=3):
            dismiss()
            step('t_' + tag + '_settings')
        bar_tap('Medicines', wait=3)
    log('  theme matrix done:', len(MATRIX))
    save_logcat('b109')

# ---------- suite b111: the 24-avatar set in the signup picker and on the profile ----------
def suite_b111():
    """The two places runs 109/110 could not reach: the avatar picker grid on the
    create-account form and the profile header. Talk author rows are in b110."""
    for (st, md) in ((0, 0), (0, 1)):
        tag = 'b111_st%d_m%d' % (st, md)
        adb('shell', 'pm', 'clear', PKG); time.sleep(2)
        if not set_appearance(st, md, 0, 0):
            log('!! prefs not written for', tag); continue
        relaunch(wait=9)
        if not launch():
            log('!! launch failed for', tag); continue
        if not tap(r'Create Account|\u0625\u0646\u0634\u0627\u0621 \u062d\u0633\u0627\u0628', wait=3):
            log('  [miss] create-account entry'); continue
        time.sleep(1)
        tap(r'User|\u0645\u0633\u062a\u062e\u062f\u0645|\u0645\u0631\u064a\u0636', wait=1.5)
        ns = scroll_to_end(tag + '_form', max_swipes=6)
        lab = [x for x in ns if re.search(r'choose avatar|\u0623\u0641\u0627\u062a\u0627\u0631', x['text'] or '')]
        log('  picker label present:', bool(lab))
        if lab:
            y = lab[0]['cy'] + 250
            log('  tapping first face at y=%d' % y)
            tapxy(110, y, wait=1.5)
            step(tag + '_picked')
    # profile header avatar: sign in, then the account card at the top of Settings
    if login_qa():
        bar_tap('Settings', wait=5); dismiss()
        scroll_to_top(4)
        if not tap(r'\u062d\u0633\u0627\u0628\u064a|My account|\u0627\u0644\u0645\u0644\u0641|Profile|Dr\. QA Test|moatazyounes96', wait=3):
            tapxy(540, 470, wait=3)
        step('b111_profile', scroll=1)
        log('  profile reached:', bool(find(r'Edit|\u062a\u0639\u062f\u064a\u0644|Posts|\u0645\u0646\u0634\u0648\u0631\u0627\u062a')))
    else:
        log('!! login failed for the profile step')
    save_logcat('b111')

if SUITE in ('b111',):
    guard(suite_b111, 'b111')

# ---------- suite b112: picker + profile header + full posting flow in one run ----------
def suite_b112():
    ok = {}
    def mark(k, v, why=''):
        ok[k] = v
        log('  RESULT %s = %s %s' % (k, 'PASS' if v else 'FAIL', why))
    # 1. signup avatar picker (fresh install opens on Sign In)
    if not launch():
        log('!! launch failed'); return
    if tap(r'Create Account|\u0625\u0646\u0634\u0627\u0621 \u062d\u0633\u0627\u0628', wait=3):
        tap(r'User|\u0645\u0633\u062a\u062e\u062f\u0645|\u0645\u0631\u064a\u0636', wait=1.5)
        ns = scroll_to_end('b112_form', max_swipes=6)
        lab = [x for x in ns if re.search(r'choose avatar|\u0623\u0641\u0627\u062a\u0627\u0631', x['text'] or '')]
        if lab:
            tapxy(293, lab[0]['cy'] + 232, wait=1.5)
            step('b112_picker_picked')
            mark('picker_grid', True, 'label found, face tapped')
        else:
            mark('picker_grid', False, 'avatar label not found')
        tap(r'^Sign in$|^Sign In$|\u062a\u0633\u062c\u064a\u0644 \u0627\u0644\u062f\u062e\u0648\u0644', wait=2)
    else:
        mark('picker_grid', False, 'create-account entry not found')
    # 2. sign in
    adb('shell', 'am', 'force-stop', PKG); time.sleep(1)
    if not login_qa():
        mark('login', False, 'login failed'); return
    mark('login', True)
    # 3. profile header
    bar_tap('Settings', wait=5); dismiss()
    scroll_to_top(4)
    if not tap(r'\u062d\u0633\u0627\u0628\u064a|My account|Profile|Dr\. QA Test|moatazyounes96', wait=3):
        tapxy(540, 470, wait=3)
    ns = step('b112_profile', scroll=1)
    chip = bool(find(r'Choose a username|\u0627\u062e\u062a\u0631 \u0627\u0633\u0645'))
    dlg = bool(find(r'^Later$|\u0644\u0627\u062d\u0642\u0627')) or bool(find(r'It shows under your name'))
    mark('no_blocking_dialog', not dlg, 'chip visible=%s dialog=%s' % (chip, dlg))
    mark('profile_header', bool(find(r'Edit|\u062a\u0639\u062f\u064a\u0644|Posts|\u0645\u0646\u0634\u0648\u0631\u0627\u062a|Helpful')), ' | '.join(texts(ns))[:200])
    key(4); time.sleep(2)
    # 4. posting flow
    bar_tap('talk', wait=5); dismiss()
    step('b112_talk_home')
    if not tap(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629', wait=3):
        mark('compose_open', False, 'share row not found'); return
    step('b112_compose')
    mark('compose_open', True)
    if tap(r'\+ New topic|\+ \u0645\u0648\u0636\u0648\u0639 \u062c\u062f\u064a\u062f', wait=2):
        fill_field_by_label(r'Type a topic name|\u0627\u0643\u062a\u0628 \u0627\u0633\u0645', 'qatopic')
        key(4); time.sleep(1)
        step('b112_new_topic')
        mark('new_topic', bool(find(r'qatopic|#New topic')))
    else:
        mark('new_topic', False, 'chip not found')
    if tap(r'Talk about a specific drug|\u0627\u0644\u062a\u062d\u062f\u062b \u0639\u0646 \u062f\u0648\u0627\u0621', wait=3):
        fill_field_by_label(r'Search by name|\u0627\u0628\u062d\u062b \u0628\u0627\u0644\u0627\u0633\u0645', 'Panadol')
        time.sleep(4)
        step('b112_drug_search')
        ns = dump()
        hits = [x for x in ns if x['click'] and 'EditText' not in x['cls'] and x['text'] and re.search('panadol', x['text'], re.I)]
        if hits:
            tapxy(hits[0]['cx'], hits[0]['cy'], wait=2)
            step('b112_drug_picked')
            mark('drug_pick', bool(find(r'Panadol')), 'picked ' + (hits[0]['text'] or '')[:40])
        else:
            mark('drug_pick', False, 'no suggestion row for Panadol')
            tap(r'^Close$|^\u0625\u063a\u0644\u0627\u0642$', wait=1)
    else:
        mark('drug_pick', False, 'drug row not found')
    fill_field_by_label(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629', 'QA test post body. Will be removed.')
    key(4); time.sleep(1)
    step('b112_compose_filled')
    tap(r'^Post$|^\u0646\u0634\u0631$', wait=6); time.sleep(6)
    ns = step('b112_after_post', scroll=1)
    err = [t for t in texts(ns) if re.search(r'Could not post|INVALID|\u062a\u0639\u0630\u0631 \u0627\u0644\u0646\u0634\u0631', t)]
    posted = bool(find(r'QA test post')) or bool(find(r'Pending review|\u0642\u064a\u062f \u0627\u0644\u0645\u0631\u0627\u062c\u0639\u0629'))
    mark('post_created', posted and not err, 'error text: %s' % err[:1])
    # 5. my post on profile + nulls check
    bar_tap('Settings', wait=5); dismiss(); scroll_to_top(3)
    if not tap(r'\u062d\u0633\u0627\u0628\u064a|My account|Profile|Dr\. QA Test|moatazyounes96', wait=3):
        tapxy(540, 470, wait=3)
    ns = step('b112_profile_after', scroll=2)
    alltxt = ' | '.join(texts(ns))
    mark('no_null_text', not re.search(r'\bnull\b|\bundefined\b|\bNaN\b', alltxt), alltxt[:160])
    mark('post_on_profile', bool(find(r'QA test post')))
    log('  SUMMARY', json.dumps(ok))
    save_logcat('b112')

if SUITE in ('b112',):
    guard(suite_b112, 'b112')

if SUITE in ('b110',):
    guard(suite_b110, 'b110')

if SUITE in ('b109',):
    guard(suite_b109, 'b109')


# ---------- suite b116: username limit, Edit account, password, header, composer ----------
def open_profile_b116():
    bar_tap('Settings', wait=5); dismiss(); scroll_to_top(3)
    if not tap(r'\u062d\u0633\u0627\u0628\u064a|My account|Profile|Dr\. QA Test|moatazyounes96', wait=3):
        tapxy(540, 470, wait=3)

def edit_sweep_b116(tag, deep):
    ok = {}
    open_profile_b116()
    ns = step('b116_%s_profile' % tag, scroll=1)
    ok['header'] = bool(find(r'Posts|\u0645\u0646\u0634\u0648\u0631\u0627\u062a'))
    scroll_to_top(3)
    if not tap(r'^Edit account$|^\u062a\u0639\u062f\u064a\u0644 \u0627\u0644\u062d\u0633\u0627\u0628$', wait=3):
        ok['edit_open'] = False; return ok
    ok['edit_open'] = True
    step('b116_%s_edit' % tag, scroll=3)
    scroll_to_top(4)
    for _i in range(8):
        if find(r'^Username$|\u0627\u0633\u0645 \u0627\u0644\u0645\u0633\u062a\u062e\u062f\u0645'):
            break
        swipe_up(0.3); time.sleep(1)
    if deep:
        for name, val in (('free', 'qa.free%d' % (int(time.time()) % 100000)), ('reserved', 'admin'), ('long31', 'a' * 31), ('taken', os.environ.get('TAKEN', 'karim_fathy'))):
            if fill_field_by_label(r'^Username$|\u0627\u0633\u0645 \u0627\u0644\u0645\u0633\u062a\u062e\u062f\u0645', val):
                key(4); time.sleep(4)
                ns = step('b116_%s_user_%s' % (tag, name))
                ok['user_' + name] = ' | '.join(texts(ns))[:260]
        # save with a free value
        val = 'qa.free%d' % (int(time.time()) % 100000)
        fill_field_by_label(r'^Username$|\u0627\u0633\u0645 \u0627\u0644\u0645\u0633\u062a\u062e\u062f\u0645', val)
        key(4); time.sleep(4)
        if tap(r'^Save public profile$|^\u062d\u0641\u0638 \u0627\u0644\u0645\u0644\u0641 \u0627\u0644\u0639\u0627\u0645$', wait=5) or tap_scroll(r'^Save public profile$|^\u062d\u0641\u0638 \u0627\u0644\u0645\u0644\u0641 \u0627\u0644\u0639\u0627\u0645$', wait=5):
            ns = step('b116_%s_user_saved' % tag)
            ok['save_free'] = ' | '.join(texts(ns))[:260]
    # email change panel, then the password screen
    CH = r'^Change$|^\u062a\u063a\u064a\u064a\u0631$'
    CA = r'^Cancel$|^\u0625\u0644\u063a\u0627\u0621$'
    if tap_scroll(CH, wait=3):
        ns = step('b116_%s_email' % tag, scroll=1)
        ok['email_panel'] = ' | '.join(texts(ns))[:260]
        tap(CA, wait=2)
    if tap_scroll(CH, nth=1, wait=3):
        ns = step('b116_%s_password' % tag, scroll=1)
        ok['password_screen'] = ' | '.join(texts(ns))[:260]
        key(4); time.sleep(1)
    key(4); time.sleep(2)
    return ok

def set_arabic_ui():
    """Arabic through the app's own Settings > Language control (no pref write)."""
    bar_tap('Settings', wait=5); dismiss(); scroll_to_top(3)
    hit = tap_scroll(r'^\u0639\u0631\u0628\u064a$', tries=25, wait=3)
    log('  language control tapped:', hit)
    time.sleep(3)
    step('b116_lang_after_tap')
    return hit

def role_line_check():
    res = {}
    bar_tap('talk', wait=5); dismiss(); scroll_to_top(3)
    for nm in (r'Karim Fathy', r'Tamer Gamal'):
        for _i in range(30):
            x = find(nm)
            if x and 450 < x['cy'] < 1650:
                break
            swipe_up(0.25); time.sleep(1)
        else:
            continue
        adb('shell', 'input', 'tap', str(x['cx']), str(x['cy'])); time.sleep(4)
        ns = step('b116_role_profile', scroll=1)
        t = ' | '.join(texts(ns))
        res['profile_texts'] = t[:300]
        res['role_pharmacist'] = bool(re.search(r'Pharmacist', t))
        res['no_verified_badge'] = not re.search(r'Verified', t)
        key(4); time.sleep(2)
        return res
    res['opened'] = False
    return res

def picker_check():
    res = {}
    adb('shell', 'am', 'force-stop', PKG); time.sleep(1)
    adb('shell', 'pm', 'clear', PKG); time.sleep(2)
    if not launch():
        return {'launch': False}
    if not tap(r'Create Account', wait=3):
        return {'create_account': False}
    tap(r'^User$|User', wait=1)
    found = False
    for _i in range(10):
        if find(r'^Men$'):
            found = True; break
        swipe_up(0.3); time.sleep(1)
    res['found_men_label'] = found
    step('b116_picker', scroll=1)
    ns = dump(); res['women_label'] = bool(find(r'^Women$'))
    return res

def suite_b116():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    # light
    set_appearance(0, 0, 0, 0); relaunch()
    res['light'] = edit_sweep_b116('light', True)
    # dark
    set_appearance(0, 1, 0, 0); relaunch()
    res['dark'] = edit_sweep_b116('dark', False)
    # composer + talk feed (light)
    set_appearance(0, 0, 0, 0); relaunch()
    bar_tap('talk', wait=5); dismiss()
    step('b116_talk_home')
    if tap(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629', wait=3):
        ns = step('b116_compose')
        txt = ' | '.join(texts(ns))
        res['composer_no_new_topic'] = not re.search(r'New topic|\u0645\u0648\u0636\u0648\u0639 \u062c\u062f\u064a\u062f', txt)
        res['composer_note'] = bool(re.search(r'added automatically|\u064a\u064f\u0636\u0627\u0641 \u062a\u0644\u0642\u0627\u0626\u064a\u064b\u0627', txt))
        chips = [x for x in ns if x['click'] and re.match(r'^#', x['text'] or '')]
        if chips:
            tapxy(chips[0]['cx'], chips[0]['cy'], wait=2)
            ns = step('b116_compose_chip')
            res['chip_inserts_hashtag'] = any(re.search(r'#', x['text'] or '') and 'EditText' in x['cls'] for x in ns)
        else:
            res['chip_inserts_hashtag'] = False
        fill_field_by_label(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629|#', 'QA hashtag post #qahashtag will be removed')
        key(4); time.sleep(1)
        step('b116_compose_tag_filled')
        tap(r'^Post$|^\u0646\u0634\u0631$', wait=6); time.sleep(6)
        ns = step('b116_after_tag_post', scroll=1)
        res['post_with_tag'] = bool(find(r'QA hashtag post|qahashtag')) or bool(find(r'Pending review'))
    # no hashtag
    bar_tap('talk', wait=5)
    if tap(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629', wait=3):
        fill_field_by_label(r'Share a thought|\u0634\u0627\u0631\u0643 \u0641\u0643\u0631\u0629', 'QA plain post no tag will be removed')
        key(4); time.sleep(1)
        tap(r'^Post$|^\u0646\u0634\u0631$', wait=6); time.sleep(6)
        ns = step('b116_after_plain_post', scroll=1)
        res['post_without_tag'] = bool(find(r'QA plain post')) or bool(find(r'Pending review'))
    res['role_line'] = role_line_check()
    # Arabic through the in-app control
    set_arabic_ui()
    res['arabic'] = edit_sweep_b116('ar', False)
    ns = dump(); res['arabic_has_arabic'] = any(re.search(r'[\u0600-\u06FF]', (x['text'] or '')) for x in ns)
    save_logcat('b116')
    res['picker'] = picker_check()
    log('  SUMMARY', json.dumps(res, ensure_ascii=False))

if SUITE in ('b116',):
    guard(suite_b116, 'b116')

# ---------------- suite b120: cosmetics build 1120 ----------------
def wait_for(pat, tries=30, gap=2.0):
    """Poll until the screen shows pat. A live price check can take ~20s, and the
    sheet shows its fetching state meanwhile, so a fixed sleep would either race
    or waste a minute."""
    for i in range(tries):
        ns = dump()
        if find(pat, ns=ns):
            return ns, i
        time.sleep(gap)
    return dump(), -1

def open_sheet(tag, scroll=3):
    if not tap(r'^Pharmacy prices$', wait=3):
        step(tag + '_nobutton')
        return None, -1
    ns, waited = wait_for(r'Warehouse offers|Average price|No average|Prices not checked|Could not fetch|No match at this source', tries=45, gap=2.0)
    log('  sheet %s ready after %d polls' % (tag, waited))
    ns = step(tag, scroll=scroll)
    return ns, waited

def suite_b120():
    """What build 1120 has to prove: one burst of typing makes one result list,
    the drug price sheet shows Chefaa and Egypt-only DrugEye rows, the cosmetics
    detail fills name/image/description/availability, the cosmetics sheet shows a
    same-pack average with per-source rows, and Settings shows the role-based
    verification label."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    # ---- 1. debounce: type the whole query in one burst, watch the list ----
    ensure(); tapxy(540, 497, wait=3)
    ns = dump(); fld = next((x for x in ns if 'EditText' in x['cls']), None)
    if fld:
        tapxy(fld['cx'], fld['cy'], wait=1)
    clear_all()
    t0 = time.time()
    adb('shell', 'input', 'text', shlex.quote('Panadol Extra'.replace(' ', '%s')))
    burst = int((time.time() - t0) * 1000)
    seen = []
    for i in range(12):
        ns = dump()
        rows = [x for x in ns if x['click'] and 700 < x['cy'] < 2000]
        sig = tuple([t for t in texts(ns) if t][:5])
        seen.append((round(time.time() - t0, 1), len(rows), sig))
        if rows and i >= 2:
            break
        time.sleep(0.3)
    log('  debounce burst_ms=%d samples=%s' % (burst, json.dumps([[s[0], s[1]] for s in seen])))
    res['debounce_burst_ms'] = burst
    res['debounce_samples'] = [[s[0], s[1]] for s in seen]
    lists = {s[2] for s in seen if s[1]}
    res['debounce_settled_lists'] = len(lists)
    res['debounce_first_list_is_final'] = (len(lists) == 1)
    ns = step('b120_search_results')
    res['search_rows'] = len([x for x in ns if x['click'] and 700 < x['cy'] < 2000])

    # ---- 2. drug detail + live price sheet (Chefaa + DrugEye, Egypt only) ----
    if open_first_result('panadol'):
        ns = step('b120_drug_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['drug_detail_opened'] = bool(re.search(r'Panadol', t, re.I))
        ns2, waited = open_sheet('b120_drug_prices', scroll=3)
        t = ' | '.join(texts(ns2 or []))
        res['drug_sheet_chefaa'] = bool(re.search(r'Chefaa', t))
        res['drug_sheet_drugeye'] = bool(re.search(r'Warehouse offers \(DrugEye\)', t))
        res['drug_sheet_sources'] = bool(re.search(r'^Sources$', t, re.M)) or ' | Sources | ' in t
        res['drug_sheet_egypt_rows'] = bool(re.search(r'مصر|الدقهلية|المنوفية|البحيرة|الفيوم|الجيزة|القاهرة', t))
        res['drug_sheet_no_saudi'] = not bool(re.search(r'Saudi|السعودية|الرياض|جدة|الدمام', t))
        res['drug_sheet_fetching_state'] = bool(re.search(r'Fetching prices|not checked yet|not checked', t))
        log('  drug sheet flags:', json.dumps({k: res[k] for k in res if k.startswith('drug_sheet')}, ensure_ascii=False))
    key(4); time.sleep(1.5); key(4); time.sleep(2)

    # ---- 3. cosmetics detail + aggregate price sheet ----
    ok = type_in_search('Depiwhite Eye')
    log('  typed cosmetics query:', ok)
    if open_first_result('cos'):
        ns = step('b120_cos_detail', scroll=2)
        t = ' | '.join(texts(ns))
        res['cos_detail_name'] = bool(re.search(r'Depiwhite', t, re.I))
        res['cos_detail_same_brand'] = bool(re.search(r'Same brand|In prices', t))
        res['cos_detail_availability'] = bool(re.search(r'Availability|التوفر|In stock|Out of stock|Available', t))
        res['cos_detail_no_placeholders'] = not bool(re.search(r'\bNone\b|\bUnknown\b|\bnull\b', t))
        ns2, waited = open_sheet('b120_cos_prices', scroll=3)
        t = ' | '.join(texts(ns2 or []))
        res['cos_sheet_average'] = bool(re.search(r'Average price|No average', t))
        res['cos_sheet_same_pack'] = bool(re.search(r'same pack', t))
        res['cos_sheet_sources'] = bool(re.search(r'Chefaa', t)) and bool(re.search(r'Bloom|Feel22|Drug Eye', t))
        res['cos_sheet_count'] = bool(re.search(r'from \d+ pharmacies', t))
        res['cos_sheet_no_placeholders'] = not bool(re.search(r'\bNone\b|\bUnknown\b', t))
        log('  cos sheet flags:', json.dumps({k: res[k] for k in res if k.startswith('cos_')}, ensure_ascii=False))
    key(4); time.sleep(1.5); key(4); time.sleep(2)

    # ---- 4. Settings verification label ----
    bar_tap('Settings', wait=4); dismiss()
    ns = step('b120_settings_top', scroll=1)
    t = ' | '.join(texts(ns))
    if not re.search(r'Verified|Not verified|موثق', t):
        swipe_up(0.45); time.sleep(1)
        ns = step('b120_settings_scroll2', scroll=1)
        t = ' | '.join(texts(ns))
    m = re.search(r'(Verified account|Verified doctor|Verified dentist|Verified pharmacist|Not verified|حساب موثق|طبيب موثق|صيدلي موثق|غير موثق)', t)
    res['settings_verified_label'] = m.group(1) if m else None
    log('  settings verified label:', res['settings_verified_label'])

    # ---- 5. drug regression after the cosmetics work ----
    bar_tap('Medicines', wait=4); ensure()
    type_in_search('Augmentin')
    ns = step('b120_regression_search', scroll=1)
    res['regression_rows'] = len([x for x in ns if x['click'] and 700 < x['cy'] < 2000])
    if open_first_result('augmentin'):
        ns = step('b120_regression_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['regression_detail'] = bool(re.search(r'Augmentin', t, re.I))
        res['regression_no_error'] = not bool(re.search(r'Unable to load|Could not load|تعذر', t))
    save_logcat('b120')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False))

if SUITE in ('b120',):
    guard(suite_b120, 'b120')

# ---------------- suite b121: the same-pack average, on a cosmetic whose name states its size ----------------
def suite_b121():
    """One item, proven on its own: a cosmetic whose catalog name carries the pack size must show the
    average with the same-pack count and each shop's own row, because that is the case the b120 sweep
    could not reach (its product name carried no size, so the screen correctly showed no average)."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    ok = type_in_search('ACM Depiwhite Eye Contour Gel 15ml')
    log('  typed query:', ok)
    if not open_first_result('cos15'):
        log('!! no result card'); return
    ns = step('b121_cos_detail', scroll=1)
    t = ' | '.join(texts(ns))
    res['name'] = bool(re.search(r'Depiwhite Eye Contour Gel', t, re.I))
    ns2, waited = open_sheet('b121_cos_prices', scroll=2)
    t = ' | '.join(texts(ns2 or []))
    res['average_card'] = bool(re.search(r'Average price', t))
    res['no_average_card'] = bool(re.search(r'No average', t))
    res['same_pack_count'] = bool(re.search(r'from \d+ pharmacies, same pack', t))
    res['per_source_rows'] = bool(re.search(r'Chefaa', t)) and bool(re.search(r'Bloom|Feel22|Drug Eye', t))
    res['sources_note'] = bool(re.search(r'checked once every 24 hours per product', t))
    save_logcat('b121')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False))

if SUITE in ('b121',):
    guard(suite_b121, 'b121')

# ---------------- suite b122: the local index build (1.0.121) ----------------
# What this suite has to prove, one item at a time:
#   1. one burst of typing produces one result list (recorded, because a still frame cannot show it)
#   2. search by active ingredient, English
#   3. search by active ingredient, Arabic  (see the note in step 3b: the emulator cannot type Arabic)
#   4. a query with no space still matches a two-word name
#   5. a typo is offered, and labelled, as a near match
#   6. an exact query is never replaced by a near match
#   7. drug detail: Availability and Alternatives in plain words, no Unknown/None
#   8. cosmetic detail: same-brand alternatives, no placeholders
#   9. the reminder drug-name search reads the local index and labels near matches
#  10. Arabic-script query in the app, entered through the app's own Arabic suggestion

def result_rows(ns):
    return [x for x in ns if x['click'] and 700 < x['cy'] < 2000]

def focus_search():
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    if fld:
        tapxy(fld['cx'], fld['cy'], wait=1)
    return bool(fld)

def query_rows(q, tag, scroll=1):
    ensure(); tapxy(540, 497, wait=3)
    focus_search(); clear_all(); typ_slow(q); time.sleep(3)
    ns = step(tag, scroll=scroll)
    return ns, result_rows(ns)

def rec_start(path='/sdcard/b122_deb.mp4', limit=20):
    return subprocess.Popen(['adb', 'shell', 'screenrecord', '--time-limit', str(limit),
                             '--bit-rate', '4000000', path],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def rec_stop(p, name, path='/sdcard/b122_deb.mp4'):
    try:
        p.wait(timeout=60)
    except Exception:
        adb('shell', 'pkill', '-f', 'screenrecord')
        time.sleep(1)
    f = '%s/%s.mp4' % (OUT, name)
    adb('pull', path, f)
    sz = os.path.getsize(f) if os.path.exists(f) else -1
    log('  recording %s %d bytes' % (name, sz))
    return sz

def back_home():
    for _ in range(3):
        key(4); time.sleep(1.2)
    ensure(); time.sleep(1)

def suite_b122():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    # ---- 1. debounce: one burst of typing, recorded and sampled ----
    ensure(); tapxy(540, 497, wait=3)
    focus_search(); clear_all()
    rec = rec_start(limit=20)
    time.sleep(0.5)
    t0 = time.time()
    adb('shell', 'input', 'text', shlex.quote('Panadol Extra'.replace(' ', '%s')))
    burst = int((time.time() - t0) * 1000)
    seen = []
    for i in range(10):
        ns = dump()
        r = result_rows(ns)
        s = tuple([t for t in texts(ns) if t][:5])
        seen.append((round(time.time() - t0, 1), len(r), s))
        time.sleep(0.2)
    res['debounce_rec_bytes'] = rec_stop(rec, 'b122_debounce_rec')
    lists = {s[2] for s in seen if s[1]}
    res['debounce_burst_ms'] = burst
    res['debounce_samples'] = [[s[0], s[1]] for s in seen]
    res['debounce_settled_lists'] = len(lists)
    res['debounce_first_list_is_final'] = len(lists) <= 1
    log('  debounce burst_ms=%d lists=%d samples=%s' % (burst, len(lists), json.dumps(res['debounce_samples'])))
    ns = step('b122_debounce_results')
    res['debounce_rows'] = len(result_rows(ns))
    back_home()

    # ---- 2. active ingredient, English (Tadalafil is in the ingredient column of 74 rows and in no name) ----
    ns, rows = query_rows('Tadalafil', 'b122_ing_en')
    t = ' | '.join(texts(ns))
    res['ing_en_rows'] = len(rows)
    res['ing_en_typed'] = bool(re.search(r'Tadalafil', t, re.I))
    res['ing_en_no_exact_name'] = not bool(re.search(r'^Tadalafil$', t, re.M))
    log('  ingredient EN rows=%d' % len(rows))
    back_home()

    # ---- 3a. active ingredient, Arabic: try the clipboard route first ----
    ar = 'تادالافيل'
    ensure(); tapxy(540, 497, wait=3)
    focus_search(); clear_all()
    clip = adb('shell', 'cmd', 'clipboard', 'set-text', ar).strip()
    log('  cmd clipboard set-text:', clip[:160])
    adb('shell', 'input', 'keyevent', '279'); time.sleep(2.5)
    got = None
    for x in dump():
        if 'EditText' in x['cls']:
            got = x['text']
    log('  field after paste:', repr(got))
    res['ar_clipboard_out'] = clip[:120]
    res['ar_clipboard_typed'] = bool(got and ar in got)
    if not res['ar_clipboard_typed'] and ensure_ime():
        # `cmd clipboard` is not on this image, so type the Arabic ingredient through ADBKeyboard
        # instead of dropping the case.
        focus_search(); clear_all()
        type_unicode(ar)
        time.sleep(3)
        got2 = None
        for x in dump():
            if 'EditText' in x['cls']:
                got2 = x['text']
        log('  field after adbkeyboard:', repr(got2))
        res['ar_typed_arabic_ing'] = bool(got2 and ar in got2)
        res['ar_clipboard_typed'] = res['ar_typed_arabic_ing']
        restore_ime()
    if res['ar_clipboard_typed']:
        time.sleep(2.5)
        ns = step('b122_ing_ar', scroll=1)
        res['ing_ar_rows'] = len(result_rows(ns))
        log('  ingredient AR rows=%d' % res['ing_ar_rows'])
    back_home()

    # ---- 4. no-space query ----
    ns, rows = query_rows('nebiletplus', 'b122_nospace')
    t = ' | '.join(texts(ns))
    res['nospace_rows'] = len(rows)
    res['nospace_matched'] = bool(re.search(r'Nebilet', t, re.I))
    log('  no-space rows=%d matched=%s' % (len(rows), res['nospace_matched']))
    back_home()

    # ---- 5. a typo must be offered as a near match, and labelled ----
    ns, rows = query_rows('tenotns', 'b122_typo')
    t = ' | '.join(texts(ns))
    res['typo_rows'] = len(rows)
    res['typo_near_label'] = bool(re.search(r'near match|Near match|قريب إملائياً', t))
    res['typo_found_tenotens'] = bool(re.search(r'Tenotens', t, re.I))
    log('  typo rows=%d label=%s found=%s' % (len(rows), res['typo_near_label'], res['typo_found_tenotens']))
    # Tapping a near-match suggestion must search the plain name, not the label with its note.
    hit = find(r'Tenotens')
    if hit:
        tapxy(hit['cx'], hit['cy'], wait=4.5)
        ns2 = step('b122_typo_click')
        t2 = ' | '.join(texts(ns2))
        fld2 = next((x for x in ns2 if 'EditText' in x['cls']), None)
        res['typo_click_field'] = (fld2['text'] if fld2 else None)
        res['typo_click_clean_query'] = bool(fld2 and 'near match' not in (fld2['text'] or '').lower())
        res['typo_click_rows'] = len(result_rows(ns2))
        res['typo_click_no_empty'] = not bool(re.search(r'No results found|لا توجد نتائج', t2))
        log('  typo click field=%r rows=%d empty=%s' % (res['typo_click_field'], res['typo_click_rows'], not res['typo_click_no_empty']))
    back_home()

    # ---- 6. an exact query keeps exact results, no near match on top ----
    ns, rows = query_rows('Nebilet Plus', 'b122_exact')
    t = ' | '.join(texts(ns))
    res['exact_rows'] = len(rows)
    res['exact_first_is_exact'] = bool(re.search(r'Nebilet Plus', t, re.I))
    res['exact_no_near_label'] = not bool(re.search(r'near match|Near match', t))
    log('  exact rows=%d exact_first=%s no_near=%s' % (len(rows), res['exact_first_is_exact'], res['exact_no_near_label']))
    back_home()

    # ---- 7. drug detail: Availability and Alternatives in plain words ----
    ns, rows = query_rows('Panadol Extra', 'b122_drug_search')
    if open_first_result('panadolextra'):
        # the card truncates the title ("Panadol Ext...") and the tiles sit below the fold,
        # so collect the texts of every scroll step before judging
        ns = step('b122_drug_detail', scroll=3)
        seen = []
        for i in range(4):
            seen += texts(dump())
            swipe_up(0.45); time.sleep(1)
        t = ' | '.join(seen)
        res['drug_detail_opened'] = bool(re.search(r'Drug details', t, re.I))
        res['drug_availability_tile'] = bool(re.search(r'Availability', t))
        res['drug_avail_worded'] = bool(re.search(r'In stock at \d+ pharmac|Not checked yet|Not in stock at the pharmacies checked', t))
        res['drug_alternatives_tile'] = bool(re.search(r'Alternatives', t))
        res['drug_alts_worded'] = bool(re.search(r'\d+ found|No alternatives', t))
        res['drug_no_placeholders'] = not bool(re.search(r'\bUnknown\b|\bNone\b|\bnull\b', t))
        log('  drug detail:', json.dumps({k: res[k] for k in res if k.startswith('drug_')}, ensure_ascii=False))
    back_home()

    # ---- 8. cosmetic detail: same-brand alternatives from the index, no placeholders ----
    ns, rows = query_rows('ACM Depiwhite Eye Contour Gel 15ml', 'b122_cos_search')
    if open_first_result('cos15'):
        ns = step('b122_cos_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['cos_detail_opened'] = bool(re.search(r'Depiwhite', t, re.I))
        res['cos_same_brand_tile'] = bool(re.search(r'Same brand', t))
        res['cos_alts_worded'] = bool(re.search(r'\d+ found|No alternatives', t))
        res['cos_no_placeholders'] = not bool(re.search(r'\bUnknown\b|\bNone\b|\bnull\b', t))
        log('  cos detail:', json.dumps({k: res[k] for k in res if k.startswith('cos_')}, ensure_ascii=False))
    back_home()

    # ---- 9. reminder drug-name search from the local index ----
    nav('Reminders', wait=4); dismiss()
    ns = step('b122_reminders', scroll=1)
    added = False
    for p in (r'^\+$', r'إضافة|Add'):
        if tap(p, wait=3):
            added = True; break
    if not added:
        for (x, y) in ((980, 1900), (540, 1900), (990, 320)):
            adb('shell', 'input', 'tap', str(x), str(y)); time.sleep(3)
            if find(r'Medicine|الدواء|Drug'):
                added = True; break
    if added:
        ns = step('b122_reminder_add', scroll=1)
        flds = [x for x in ns if 'EditText' in x['cls']]
        res['reminder_fields'] = len(flds)
        scroll_to_top(3); time.sleep(1)
        ns = dump()
        flds = [x for x in ns if 'EditText' in x['cls']]
        box = next((x for x in flds if 'Search catalog' in (x['text'] or x['desc']) or 'custom name' in (x['text'] or x['desc'])), None)
        if box is None and flds:
            box = flds[0]
        if box:
            tapxy(box['cx'], box['cy'], wait=2)
        log('  reminder box:', (box['text'] or box['desc'])[:40] if box else None)
        clear_all()
        adb('shell', 'input', 'text', shlex.quote('tenotns'))
        time.sleep(4.5)
        ns = step('b122_reminder_suggest')
        t = ' | '.join(texts(ns))
        res['reminder_suggest_found'] = bool(re.search(r'Tenotens', t, re.I))
        res['reminder_near_label'] = bool(re.search(r'near match|قريب إملائياً', t))
        log('  reminder:', json.dumps({k: res[k] for k in res if k.startswith('reminder_')}, ensure_ascii=False))
    else:
        log('  add-plan control not found')
    back_home()

    # ---- 10. Arabic script query, entered through the app's own Arabic suggestion ----
    # The emulator's `input text` drops non-ASCII, so Arabic is reached the way a user would:
    # switch the app to Arabic, type latin letters, tap the Arabic name the app offers.
    nav('Medicines', wait=3)
    ns0 = dump()
    pill = next((x for x in ns0 if (x['text'] or '').strip() == 'ع' and x['b'][1] < 400), None)
    res['pill_found'] = bool(pill)
    log('  language pill:', pill['b'] if pill else None)
    if pill:
        tapxy(pill['cx'], pill['cy'], wait=3)
        ns_chk = dump()
        if find(r'What are you looking for'):
            # the glyph box can be smaller than the touch target: tap the pill's own coordinates
            tapxy(979, 209, wait=3)
        ns = step('b122_ar_ui')
        t = ' | '.join(texts(ns))
        res['ar_ui_on'] = bool(re.search(r'عن ماذا تبحث|ابحث عن|المبيدات', t))
        # Type the Arabic name for real, through the ADBKeyboard IME: the emulator's own
        # `input text` drops non-ASCII, and the app's Arabic matching has to be proven by an
        # Arabic query, not by a Latin one that happens to match.
        tapxy(540, 497, wait=2)
        clear_all()
        ensure_ime()
        type_unicode('بانادول')
        time.sleep(3.5)
        ns = step('b122_ar_suggest')
        t = ' | '.join(texts(ns))
        res['ar_suggest_offered'] = bool(re.search(r'بانادول', t))
        res['ar_typed_arabic'] = bool(re.search(r'بانادول', t))
        res['ar_rows'] = len(result_rows(ns))
        hit = find(r'بانادول')
        if hit:
            tapxy(hit['cx'], hit['cy'], wait=4.5)
            ns = step('b122_ar_query', scroll=1)
            t = ' | '.join(texts(ns))
            res['ar_query_in_field'] = bool(re.search(r'بانادول', t))
            res['ar_query_rows'] = len(result_rows(ns))
            log('  arabic query rows=%d' % res['ar_query_rows'])
        # ensure() looks for the English placeholder, so do not use it while the app is in Arabic
        key(4); time.sleep(1.2); key(4); time.sleep(1.5)
        # leave the app in English, as it was found. nav() matches the English tab labels, so it
        # cannot switch back from Arabic; the pill shows the language it switches to ("EN"), tap it.
        restore_ime()
        ns3 = dump()
        back = next((x for x in ns3 if (x['text'] or '').strip().upper() == 'EN' and x['b'][1] < 400), None)
        if back:
            tapxy(back['cx'], back['cy'], wait=4)
        for _ in range(4):
            if find(r'What are you looking for'):
                break
            time.sleep(1.5)
        res['lang_back_to_english'] = bool(find(r'What are you looking for'))
        log('  language back to english:', res['lang_back_to_english'])
    else:
        log('  language pill not found')

    save_logcat('b122')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False))

if SUITE in ('b122', 'b122b123', 'b122b123b124'):
    guard(suite_b122, 'b122')

# ---------------- suite b123: the cosmetics "Update price" button, on the device ----------------
# Moa reported that Update price on a cosmetics page returns nothing. This suite captures what the
# sheet says before and after the tap, so the cause is visible: a failed fetch, a source saying
# "no match", or the 25-second Drug Eye throttle marking that source unchecked.

def sheet_texts(tag):
    ns = dump()
    t = [x['text'] or x['desc'] for x in ns if (x['text'] or x['desc'])]
    shot(tag)
    log('== %s: %s' % (tag, ' | '.join(t)[:700]))
    return t

def open_cos_prices(name, tag):
    ensure(); tapxy(540, 497, wait=3)
    focus_search(); clear_all(); typ_slow(name); time.sleep(3.5)
    if not open_first_result(tag):
        return None
    time.sleep(2)
    if not tap(r'^Pharmacy prices$', wait=3):
        tap_scroll(r'^Pharmacy prices$', wait=3)
    time.sleep(6)
    return sheet_texts(tag + '_sheet')

def update_price_once(tag):
    hit = find(r'^Update price$') or find(r'تحديث السعر')
    if not hit:
        tap_scroll(r'^Update price$', wait=2)
        hit = find(r'^Update price$') or find(r'تحديث السعر')
    if not hit:
        log('  [no Update price button]', tag)
        return None
    tapxy(hit['cx'], hit['cy'], wait=1)
    shot(tag + '_tapped')
    time.sleep(3)
    mid = sheet_texts(tag + '_during')
    time.sleep(14)
    after = sheet_texts(tag + '_after')
    return mid, after

def suite_b123():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    before = open_cos_prices('ACM Depiwhite Eye Contour Gel 15ml', 'b123_cos1')
    if before:
        res['cos1_before'] = ' | '.join(before)[:400]
        res['cos1_before_has_price'] = bool(re.search(r'\d+\s?(EGP|ج\.م)', res['cos1_before']))
        r = update_price_once('b123_cos1')
        if r:
            mid, after = r
            res['cos1_during'] = ' | '.join(mid)[:300]
            res['cos1_after'] = ' | '.join(after)[:400]
            res['cos1_changed'] = (' | '.join(after) != ' | '.join(before))
            res['cos1_after_has_price'] = bool(re.search(r'\d+\s?(EGP|ج\.م)', res['cos1_after']))
            res['cos1_after_failed'] = bool(re.search(r'Could not fetch|تعذر جلب', res['cos1_after']))
            res['cos1_after_no_match_all'] = ('No match at this source' in res['cos1_after']) and not res['cos1_after_has_price']
            res['cos1_drugeye_unchecked'] = bool(re.search(r'Not checked yet|لم يُفحص بعد', res['cos1_after']))
        log('  cos1:', json.dumps({k: res[k] for k in res if k.startswith('cos1_') and isinstance(res[k], (bool, str))}, ensure_ascii=False)[:900])
    back_home()

    before2 = open_cos_prices('Depiwhite Advanced Cream', 'b123_cos2')
    if before2:
        res['cos2_before'] = ' | '.join(before2)[:400]
        r2 = update_price_once('b123_cos2')
        if r2:
            mid2, after2 = r2
            res['cos2_after'] = ' | '.join(after2)[:400]
            res['cos2_after_has_price'] = bool(re.search(r'\d+\s?(EGP|ج\.م)', res['cos2_after']))
            res['cos2_after_failed'] = bool(re.search(r'Could not fetch|تعذر جلب', res['cos2_after']))
        log('  cos2:', json.dumps({k: res[k] for k in res if k.startswith('cos2_') and isinstance(res[k], (bool, str))}, ensure_ascii=False)[:700])
    back_home()

    save_logcat('b123')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:2000])

if SUITE in ('b123', 'b122b123', 'b122b123b124', 'b123b124'):
    guard(suite_b123, 'b123')

# ---------------- suite b124: the 2026-12-04 items ----------------
# The strength under the drug name, the live price sheet on a biological product, and the new
# verification mark on a Talk post and in Settings.
def suite_b124():
    res = {}
    if not login_qa():
        log('!! login failed'); return
    # 1. strength sits under the drug name on the detail card
    ensure(); tapxy(540, 497, wait=3)
    focus_search(); type_verified('Ibuprofen'); time.sleep(3.0)
    if open_row_by_text('Ibuprofen', 'b124_drug'):
        time.sleep(3)
        step('b124_drug_strength_under_name')
        joined = ' | '.join(texts(dump()))
        res['b124_drug_texts'] = joined[:700]
        log('  drug detail:', joined[:700])
    back_home()
    # 2. biological product: the live price sheet answers like a drug's
    ensure(); tapxy(540, 497, wait=3)
    focus_search(); type_verified('Ozempic'); time.sleep(3.0)
    if open_row_by_text('Ozempic', 'b124_bio'):
        time.sleep(2)
        if not tap(r'^Pharmacy prices$', wait=3):
            tap_scroll(r'^Pharmacy prices$', wait=3)
        time.sleep(9)
        step('b124_bio_prices')
        joined = ' | '.join(texts(dump()))
        res['b124_bio_texts'] = joined[:700]
        res['b124_bio_has_chefaa'] = bool(re.search(r'Chefaa|\u0634\u0641\u0627', joined))
        res['b124_bio_has_drugeye'] = bool(re.search(r'Drug Eye|\u062f\u0631\u0648\u062c', joined))
        res['b124_bio_failed'] = bool(re.search(r'Could not fetch|\u062a\u0639\u0630\u0631', joined))
        log('  biological sheet:', joined[:700])
        tap(r'^Close$', wait=2)
    back_home()
    # 3. the verification mark where it shows: a Talk post and the Settings row
    nav('talk', wait=5); dismiss(); time.sleep(2)
    step('b124_badge_talk', scroll=1)
    nav('Settings', wait=4); dismiss(); time.sleep(2)
    step('b124_badge_settings', scroll=1)
    save_logcat('b124')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:2000])

if SUITE in ('b124', 'b122b123b124', 'b123b124'):
    guard(suite_b124, 'b124')


# ---------------- suite b126: categories, Arabic label, leaflet letters, biocide wording (1.0.126) ----------------
def _open_any(q, tag):
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    bottom = fld['b'][3] if fld else 0
    hits = [x for x in ns if q.lower() in (x['text'] or '').lower() and x['b'][1] >= bottom]
    if not hits:
        log('  [no row text]', tag); return False
    hits.sort(key=lambda x: -((x['b'][2] - x['b'][0]) * (x['b'][3] - x['b'][1])))
    t = hits[0]
    tapxy(t['cx'], t['cy'], wait=4.5)
    return True

def _all_texts(scrolls=4):
    seen = []
    for i in range(scrolls):
        seen += texts(dump())
        swipe_up(0.45); time.sleep(1)
    return ' | '.join(seen)

def suite_b126():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    # 1. the four category chips on home
    ns = step('b126_home_cards')
    tcards = ' | '.join(texts(ns))
    res['cards_four'] = all(re.search(w, tcards) for w in ('Human Medications', 'Cosmetics', 'Biocides', 'Biological'))
    ensure(); tapxy(540, 497, wait=3)
    ns = step('b126_chips_a')
    t = ' | '.join(texts(ns))
    bio = next((x for x in ns if (x['text'] or '').strip() == 'Biocides'), None)
    if bio:
        adb('shell', 'input', 'swipe', str(bio['cx']), str(bio['cy']), '120', str(bio['cy']), '400'); time.sleep(1.5)
        ns2 = step('b126_chips_b')
        t += ' | ' + ' | '.join(texts(ns2))
    res['chips_four'] = all(re.search(w, t) for w in ('Human Medicines', 'Cosmetics', 'Biocides', 'Biologic'))
    res['chips_no_removed'] = not re.search(r'Supplement|Herbal|Device', t)
    log('  chips:', t[:400])
    back_home()
    # 2. a removed category must not surface under All
    ns, rows = query_rows('Centrum', 'b126_all_no_removed')
    t = ' | '.join(texts(ns))
    res['all_no_supplement_label'] = not re.search(r'supplement|herbal|device', t, re.I)
    res['all_rows_centrum'] = len(result_rows(ns))
    log('  All/Centrum rows=%d' % res['all_rows_centrum'])
    back_home()
    # 3. biocide: sheet wording and alternatives tile
    ns, rows = query_rows('Betadine', 'b126_bio_search')
    res['bio_search_rows'] = len(rows)
    if open_first_result('b126_bio'):
        time.sleep(3)
        t = _all_texts(3)
        res['bio_alts_not_listed'] = bool(re.search(r'Not listed for this category', t))
        res['bio_no_false_none'] = not re.search(r'No alternatives', t)
        log('  biocide detail:', t[:500])
        scroll_to_top(4)
        if not tap(r'^Pharmacy prices$', wait=3):
            tap_scroll(r'^Pharmacy prices$', wait=3)
        time.sleep(12)
        step('b126_bio_sheet')
        sh = ' | '.join(texts(dump()))
        res['bio_sheet_opened'] = bool(re.search(r'Warehouse offers|Drug Eye|Prices', sh))
        res['bio_sheet_no_medicine_word'] = not re.search(r'No warehouse offers for this medicine', sh)
        res['bio_sheet_texts'] = sh[:400]
        log('  biocide sheet:', sh[:500])
        tap(r'^Close$', wait=2)
        step('b126_bio_detail_after')
        if tap(r'Not listed for this category', wait=3):
            step('b126_bio_alts_sheet')
            a = ' | '.join(texts(dump()))
            res['bio_alts_sheet_worded'] = bool(re.search(r'does not hold alternative data', a))
            tap(r'^Close$', wait=2)
    back_home()
    # 4. Tetanus leaflet: no lettered sub-part rows
    ns, rows = query_rows('Tetanus', 'b126_tetanus_search')
    if open_first_result('b126_tet'):
        time.sleep(3)
        seen = []
        for i in range(10):
            seen += texts(dump())
            if i in (3, 6):
                step('b126_tetanus_s%d' % i)
            swipe_up(0.5); time.sleep(1)
        t = ' | '.join(seen)
        res['tetanus_letter_rows'] = len(re.findall(r'(?:^|\| )[a-hA-H][.)]\s', t))
        res['tetanus_has_leaflet'] = bool(re.search(r'Warnings|Adverse|Dosage', t))
        log('  tetanus lettered rows:', res['tetanus_letter_rows'])
    back_home()
    # 5. Arabic category label on the home recents
    nav('Medicines', wait=3)
    ns0 = dump()
    pill = next((x for x in ns0 if (x['text'] or '').strip() == '\u0639' and x['b'][1] < 400), None)
    res['pill_found'] = bool(pill)
    if pill:
        tapxy(pill['cx'], pill['cy'], wait=3)
        if find(r'What are you looking for'):
            tapxy(979, 209, wait=3)
        nav_home = dump()
        step('b126_ar_home')
        t = _all_texts(3)
        res['ar_label_present'] = bool(re.search('\u0627\u0644\u0623\u062f\u0648\u064a\u0629 \u0627\u0644\u0628\u0634\u0631\u064a\u0629|\u0645\u0633\u062a\u062d\u0636\u0631\u0627\u062a \u0627\u0644\u062a\u062c\u0645\u064a\u0644|\u0627\u0644\u0645\u0628\u064a\u062f\u0627\u062a', t))
        res['ar_no_english_category'] = not re.search(r'\b(drugs|cosmetics|biocides|biological)\b', t)
        log('  arabic home:', t[:400])
        ns3 = dump()
        back = next((x for x in ns3 if (x['text'] or '').strip().upper() == 'EN' and x['b'][1] < 400), None)
        if back:
            tapxy(back['cx'], back['cy'], wait=4)
    save_logcat('b126')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:2500])

if SUITE in ('b126',):
    guard(suite_b126, 'b126')


# ---------------- suite b127: per-category recents and the review fixes (1.0.127) ----------------
def _card_names(ns, limit=8):
    out = []
    for r in result_rows(ns)[:limit]:
        inside = [x for x in ns if (x['text'] or '').strip() and r['b'][0] <= x['cx'] <= r['b'][2] and r['b'][1] <= x['cy'] <= r['b'][3]]
        inside.sort(key=lambda x: (x['b'][1], x['b'][0]))
        if inside:
            out.append(inside[0]['text'].strip())
    return out

def _open_cat_chip(label_en, label_ar, tag):
    ns = dump()
    chip = next((x for x in ns if (x['text'] or '').strip() in (label_en, label_ar)), None)
    if not chip:
        log('  [no chip]', tag)
        return False
    tapxy(chip['cx'], chip['cy'], wait=6)
    time.sleep(3)
    return True

def suite_b127():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    # 1. per-category recents: open two drugs inside Human Medicines, come back, the list leads with them
    ensure(); tapxy(540, 497, wait=3)
    step('b127_search_open')
    if not _open_cat_chip('Human Medicines', '\u0623\u062f\u0648\u064a\u0629 \u0628\u0634\u0631\u064a\u0629', 'b127_chip'):
        back_home(); return
    ns = step('b127_cat_list')
    names = _card_names(ns)
    res['cat_names_before'] = ' | '.join(names)[:300]
    log('  category list before:', res['cat_names_before'])
    t1 = names[2] if len(names) > 2 else None
    t2 = names[3] if len(names) > 3 else None
    if t1:
        res['open1'] = open_row_by_text(t1, 'b127_open1')
        time.sleep(2); step('b127_detail1')
        key(4); time.sleep(4)
        ns1 = step('b127_after_open1')
        n1 = _card_names(ns1)
        res['after1_names'] = ' | '.join(n1)[:300]
        res['after1_leads'] = bool(n1) and n1[0] == t1
        log('  after first:', res['after1_names'], 'leads=', res['after1_leads'])
    if t2:
        res['open2'] = open_row_by_text(t2, 'b127_open2')
        time.sleep(2); step('b127_detail2')
        key(4); time.sleep(4)
        ns2 = step('b127_after_open2')
        n2 = _card_names(ns2)
        res['after2_names'] = ' | '.join(n2)[:300]
        res['after2_newest_first'] = len(n2) > 1 and n2[0] == t2
        res['after2_previous_second'] = len(n2) > 1 and n2[1] == t1
        log('  after second:', res['after2_names'], res['after2_newest_first'], res['after2_previous_second'])
    # 2. the language toggle on the search screen updates the labels in place (review fix)
    ns = dump()
    pill = next((x for x in ns if (x['text'] or '').strip() in ('EN', '\u0639')), None)
    if pill:
        tapxy(pill['cx'], pill['cy'], wait=3)
        ns3 = step('b127_lang_toggled')
        t3 = ' | '.join(texts(ns3))
        res['lang_switched'] = bool(re.search(r'\u0623\u062f\u0648\u064a\u0629 \u0628\u0634\u0631\u064a\u0629|\u0645\u0633\u062a\u062d\u0636\u0631\u0627\u062a \u062a\u062c\u0645\u064a\u0644', t3))
        res['lang_still_english'] = bool(re.search(r'Human Medicines', t3))
        log('  language toggle:', res['lang_switched'], res['lang_still_english'])
        pill2 = next((x for x in ns3 if (x['text'] or '').strip() in ('EN', '\u0639')), None)
        if pill2:
            tapxy(pill2['cx'], pill2['cy'], wait=3)
            step('b127_lang_back')
    back_home()
    save_logcat('b127')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:2000])

if SUITE in ('b127',):
    guard(suite_b127, 'b127')



# ---------------- suite b128: per-category recents with the category kept across a detail round trip ----------------
def _b128_names(ns, limit=10):
    out = []
    for n in _card_names(ns, limit):
        t = (n or '').strip()
        if not t or t in ('Clear', '\u0645\u0633\u062d'):
            continue
        if t.startswith('EGP') or t.startswith('\u062c\u0645'):
            continue
        out.append(t)
    return out

def _b128_empty_state(ns):
    s = ' | '.join(texts(ns))
    return ('Search the official catalog' in s) or ('Type medicine name or active substance above' in s) or ('\u0627\u0628\u062f\u0623 \u0627\u0644\u0628\u062d\u062b' in s)

def suite_b128():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    ensure(); tapxy(540, 497, wait=3)
    step('b128_search_open')
    if not _open_cat_chip('Human Medicines', '\u0623\u062f\u0648\u064a\u0629 \u0628\u0634\u0631\u064a\u0629', 'b128_chip'):
        back_home(); return
    ns = step('b128_cat_list')
    names = _b128_names(ns)
    res['cat_names_before'] = ' | '.join(names)[:300]
    log('  category list before:', res['cat_names_before'])
    t1 = names[2] if len(names) > 2 else (names[0] if names else None)
    t2 = names[3] if len(names) > 3 else (names[1] if len(names) > 1 else None)
    res['picked'] = '%s / %s' % (t1, t2)

    def back_and_read(tag):
        key(4); time.sleep(4)
        ns2 = step(tag)
        return ns2, _b128_names(ns2)

    if t1:
        res['open1'] = open_row_by_text(t1, 'b128_open1')
        time.sleep(2); step('b128_detail1')
        ns1, n1 = back_and_read('b128_after_open1')
        res['cat_kept_1'] = not _b128_empty_state(ns1)
        res['after1_names'] = ' | '.join(n1)[:300]
        res['lead_1'] = bool(n1) and n1[0] == t1
        log('  after first:', res['after1_names'], 'cat_kept=', res['cat_kept_1'], 'leads=', res['lead_1'])
    if t2 and res.get('cat_kept_1'):
        res['open2'] = open_row_by_text(t2, 'b128_open2')
        time.sleep(2); step('b128_detail2')
        ns2, n2 = back_and_read('b128_after_open2')
        res['cat_kept_2'] = not _b128_empty_state(ns2)
        res['after2_names'] = ' | '.join(n2)[:300]
        res['lead_2'] = bool(n2) and n2[0] == t2
        res['second_is_t1'] = len(n2) > 1 and n2[1] == t1
        log('  after second:', res['after2_names'], res['lead_2'], res['second_is_t1'])
    # language toggle: the chip labels must switch in place (English gone, Arabic chip label present)
    ns = dump()
    pill = next((x for x in ns if (x['text'] or '').strip() in ('EN', '\u0639')), None)
    if pill:
        tapxy(pill['cx'], pill['cy'], wait=4)
        time.sleep(3)
        ns3 = step('b128_lang_arabic')
        t3 = ' | '.join(texts(ns3))
        res['lang_switched'] = ('\u0623\u062f\u0648\u064a\u0629 \u0628\u0634\u0631\u064a\u0629' in t3) and ('Human Medicines' not in t3)
        res['lang_still_english'] = 'Human Medicines' in t3
        log('  language toggle:', res['lang_switched'], res['lang_still_english'])
        pill2 = next((x for x in ns3 if (x['text'] or '').strip() in ('EN', '\u0639')), None)
        if pill2:
            tapxy(pill2['cx'], pill2['cy'], wait=4)
            time.sleep(3)
            step('b128_lang_back')
    back_home()
    save_logcat('b128')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:2000])

if SUITE in ('b128',):
    guard(suite_b128, 'b128')



# ---------------- suite b129: one decisive recents check with an exact tap ----------------
def open_row_exact(q, tag):
    """Taps the smallest node whose text equals the drug name, then confirms the detail page
    is showing THAT drug. The older open_row_by_text tapped the largest box containing the
    text, which is usually the list container, so it could open a different card."""
    ns = dump()
    fld = next((x for x in ns if 'EditText' in x['cls']), None)
    bottom = fld['b'][3] if fld else 0
    cands = [x for x in ns if (x['text'] or '').strip().lower() == q.strip().lower() and x['b'][1] >= bottom]
    if not cands:
        cands = [x for x in ns if q.strip().lower() in (x['text'] or '').lower() and x['b'][1] >= bottom]
    if not cands:
        log('  [no row text]', tag); return False
    cands.sort(key=lambda x: (x['b'][2] - x['b'][0]) * (x['b'][3] - x['b'][1]))
    t = cands[0]
    for (x, y) in [(t['cx'], t['cy']), (t['cx'], min(t['cy'] + 24, t['b'][3]))]:
        tapxy(x, y, wait=4)
        ns2 = dump()
        s2 = ' | '.join(z['text'] or '' for z in ns2)
        if 'Drug details' in s2:
            same = q.strip().lower() in s2.lower()
            log('  opened at', x, y, 'same_drug=', same)
            return same
    log('  [open failed]', tag); return False

def suite_b129():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    ensure(); tapxy(540, 497, wait=3)
    step('b129_search_open')
    if not _open_cat_chip('Human Medicines', '\u0623\u062f\u0648\u064a\u0629 \u0628\u0634\u0631\u064a\u0629', 'b129_chip'):
        back_home(); return
    ns = step('b129_cat_list')
    names = _b128_names(ns)
    res['before'] = ' | '.join(names)[:300]
    log('  before:', res['before'])
    target = names[2] if len(names) > 2 else (names[0] if names else None)
    res['target'] = target
    if target:
        res['opened'] = open_row_exact(target, 'b129_open')
        time.sleep(2); step('b129_detail')
        key(4); time.sleep(4)
        ns2 = step('b129_after')
        n2 = _b128_names(ns2)
        res['after'] = ' | '.join(n2)[:300]
        res['cat_kept'] = not _b128_empty_state(ns2)
        res['leads'] = bool(n2) and n2[0] == target
        log('  after:', res['after'], 'cat_kept=', res['cat_kept'], 'leads=', res['leads'])
    back_home()
    save_logcat('b129')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:1200])

if SUITE in ('b129',):
    guard(suite_b129, 'b129')



def _prefs(tag):
    try:
        r = subprocess.run(['adb', 'shell', 'run-as', 'com.ypharma.app', 'cat',
                            '/data/data/com.ypharma.app/shared_prefs/yp_recents.xml'],
                           capture_output=True, text=True, timeout=30)
        txt = (r.stdout or '').replace('\n', ' ')
        log('  PREFS', tag, txt[:1200])
        log('  PREFS_ERR', tag, (r.stderr or '')[:200])
        return txt
    except Exception as e:
        log('  PREFS FAIL', tag, repr(e)); return ''

def suite_b130():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    ensure(); tapxy(540, 497, wait=3)
    step('b130_search_open')
    if not _open_cat_chip('Human Medicines', '\u0623\u062f\u0648\u064a\u0629 \u0628\u0634\u0631\u064a\u0629', 'b130_chip'):
        back_home(); return
    ns = step('b130_cat_list')
    names = _b128_names(ns)
    res['before'] = ' | '.join(names)[:300]
    _prefs('before_open')
    target = names[2] if len(names) > 2 else (names[0] if names else None)
    res['target'] = target
    if target:
        res['opened'] = open_row_exact(target, 'b130_open')
        time.sleep(2); step('b130_detail')
        _prefs('after_open')
        key(4); time.sleep(4)
        ns2 = step('b130_after')
        n2 = _b128_names(ns2)
        res['after'] = ' | '.join(n2)[:300]
        res['cat_kept'] = not _b128_empty_state(ns2)
        res['leads'] = bool(n2) and n2[0] == target
        _prefs('after_back')
    back_home()
    save_logcat('b130')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False)[:1200])

if SUITE in ('b130',):
    guard(suite_b130, 'b130')


# ---------------- suite headers: one still of each top bar (Home, Search, Talk, Profile) ----------------
def suite_headers():
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    step('hdr_home')
    ensure(); tapxy(540, 497, wait=3)
    step('hdr_search')
    back_home()
    nav('talk', wait=5); dismiss(); time.sleep(2)
    step('hdr_talk')
    back_home()
    nav('Settings', wait=4); dismiss(); time.sleep(2)
    if tap_scroll(r'\u0627\u0644\u0645\u0644\u0641 \u0627\u0644\u0634\u062e\u0635\u064a|My profile|^Profile$', wait=4):
        time.sleep(2)
        step('hdr_profile')
    else:
        log('  [no profile entry]')
    save_logcat('hdr')
    log('  SUMMARY headers done')

if SUITE in ('headers',):
    guard(suite_headers, 'headers')


# ---------------- suite b134: notification time, cosmetics image fill, medicine placeholder frame ----------------
# Build 1.0.134 (commit 6279977) changed three visible things and this suite captures one frame for
# each: a notifications row with its time, a cosmetics detail card whose product image fills the
# 84dp tile with no frame, and a medicine detail card that has no image source and keeps its framed
# placeholder. The Arabic pass at the end shows the time string follows the app's language.
B134_REL = r'(Just now|\d+ min ago|\d+ h ago|Yesterday|\u0627\u0644\u0622\u0646|\u0642\u0628\u0644 \d+ \u062f\u0642\u064a\u0642\u0629|\u0642\u0628\u0644 \d+ \u0633\u0627\u0639\u0629|\u0623\u0645\u0633)'
B134_DATE = r'\b\d{1,2} [A-Z][a-z]{2} \d{4}\b'

def _b134_notif(tag):
    ns = step(tag, scroll=1)
    t = ' | '.join(texts(ns))
    log('  %s texts:' % tag, t[:900])
    rel = re.findall(B134_REL, t)
    date = re.findall(B134_DATE, t)
    return {
        'rows': len([x for x in ns if 300 < x['cy'] < 1900 and (x['text'] or x['desc'])]),
        'relative': rel[:6],
        'dates': date[:6],
        'has_time': bool(rel or date),
        'no_iso': not bool(re.search(r'\d{4}-\d{2}-\d{2}T', t)),
        'arabic_ui': bool(re.search(r'[\u0600-\u06FF]', t)),
    }

def suite_b134():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    # ---- 1. Notifications: a row carries a time (relative for today, a date for older) ----
    bar_tap('Notifications', wait=4); dismiss(); time.sleep(1.5)
    n = _b134_notif('b134_notifications')
    res['notif_rows'] = n['rows']
    res['notif_relative'] = n['relative']
    res['notif_dates'] = n['dates']
    res['notif_has_time'] = n['has_time']
    res['notif_no_iso'] = n['no_iso']
    log('  notif flags:', json.dumps({k: res[k] for k in res}, ensure_ascii=False))

    # ---- 2. Cosmetics detail: the product image fills its tile, no frame around it ----
    ensure(); time.sleep(1)
    res['cos_typed'] = type_in_search('ACM Depiwhite Eye Contour Gel 15ml')
    if open_first_result('b134_cos'):
        # the image is fetched and decoded off the main thread, so give it a beat before the frame
        time.sleep(5)
        ns = step('b134_cos_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['cos_name'] = bool(re.search(r'Depiwhite', t, re.I))
        res['cos_no_error'] = not bool(re.search(r'Unable to load|Could not load|\u062a\u0639\u0630\u0631', t))
    else:
        log('  [cos] detail did not open')
    key(4); time.sleep(1.5); key(4); time.sleep(2)

    # ---- 3. Medicine detail: no image source, so the framed placeholder stays ----
    ensure(); time.sleep(1)
    res['med_typed'] = type_in_search('Panadol Extra')
    if open_first_result('b134_med'):
        time.sleep(2)
        ns = step('b134_med_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['med_name'] = bool(re.search(r'Panadol', t, re.I))
        res['med_no_error'] = not bool(re.search(r'Unable to load|Could not load|\u062a\u0639\u0630\u0631', t))
    else:
        log('  [med] detail did not open')
    key(4); time.sleep(1.5); key(4); time.sleep(2)

    # ---- 4. the same notifications screen in Arabic: the time string follows the app's language ----
    try:
        set_arabic(); time.sleep(3)
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(10)
        bar_tap('Notifications', wait=5); dismiss(); time.sleep(1.5)
        na = _b134_notif('b134_notifications_ar')
        res['notif_ar_arabic_ui'] = na['arabic_ui']
        res['notif_ar_relative'] = na['relative']
        res['notif_ar_dates'] = na['dates']
        res['notif_ar_has_time'] = na['has_time']
    except Exception as e:
        log('!! arabic notifications step failed', repr(e))
    save_logcat('b134')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False))

if SUITE in ('b134',):
    guard(suite_b134, 'b134')

# ---------------- suite b135: aerosol icon, dated shop prices, offline cache, Arabic notifications ----------------
# Build 1.0.135 changed four things this suite has to show:
# 1. An aerosol product draws a spray can, not a medicine bottle. Two aerosol rows plus one non-aerosol row,
#    so the change is visible side by side in the frames.
# 2. An antiseptic row shows the shop's own photo on its card, and its price sheet lists the shops with the day
#    each price was read.
# 3. A record opened once opens again with the network off, from the device cache. The frame after the network
#    is cut is the proof, together with the cache files listed from the app's own data directory.
# 4. The Arabic notifications pass, which failed in 1.0.134 because the pref write never landed. This run uses
#    the app's own language control instead of writing the pref behind its back.
B135_REL = r'(Just now|\d+ min ago|\d+ h ago|Yesterday|\u0627\u0644\u0622\u0646|\u0642\u0628\u0644 \d+ \u062f\u0642\u064a\u0642\u0629|\u0642\u0628\u0644 \d+ \u0633\u0627\u0639\u0629|\u0623\u0645\u0633)'
B135_DATE = r'\b\d{1,2} [A-Z][a-z]{2} \d{4}\b'

def _b135_notif(tag):
    ns = step(tag, scroll=1)
    seen = list(texts(ns))
    # The list is newest-first and can hold 15+ rows; a dated row sits below the fold, so
    # keep scrolling and accumulate what each screen shows before judging.
    for i in range(4):
        swipe_up(0.5); time.sleep(1.2)
        ns2 = dump()
        seen += texts(ns2)
        ns = ns2
    t = ' | '.join(seen)
    log('  %s texts:' % tag, t[:900])
    rel = re.findall(B135_REL, t)
    date = re.findall(B135_DATE, t)
    return {'rows': len([x for x in ns if 300 < x['cy'] < 1900 and (x['text'] or x['desc'])]),
            'relative': rel[:6], 'dates': date[:6], 'has_time': bool(rel or date),
            'no_iso': not bool(re.search(r'\d{4}-\d{2}-\d{2}T', t)),
            'arabic_ui': bool(re.search(r'[\u0600-\u06FF]', t))}

def _b135_net(on):
    if on:
        adb('shell', 'svc', 'wifi', 'enable'); adb('shell', 'svc', 'data', 'enable')
        adb('shell', 'cmd', 'connectivity', 'airplane-mode', 'disable')
    else:
        adb('shell', 'svc', 'wifi', 'disable'); adb('shell', 'svc', 'data', 'disable')
        adb('shell', 'cmd', 'connectivity', 'airplane-mode', 'enable')
    time.sleep(3)
    log('  network ->', 'on' if on else 'off')

def _b135_cache_files(tag):
    out = {}
    for d in ('files/detail_cache', 'files/image_cache'):
        try:
            ls = adb('shell', 'run-as', PKG, 'ls', '-l', d)
        except Exception as e:
            ls = 'ERR %r' % e
        n = len([l for l in (ls or '').splitlines() if '.json' in l or '.img' in l])
        out[tag + '_' + d.split('/')[-1]] = n
        log('  cache', d, 'files:', n)
    return out

def suite_b135():
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    # ---- 1. Aerosol rows: the spray can, next to a row that is not an aerosol ----
    for tag, q in (('b135_aerosol_kafrosol', 'Kafrosol 2020 Aerosol'),
                   ('b135_aerosol_raid', 'Raid Flying Insect Killer Aerosol'),
                   ('b135_not_aerosol', 'Panadol Extra')):
        ensure(); time.sleep(1)
        res[tag + '_typed'] = type_in_search(q)
        if open_first_result(tag):
            time.sleep(3)
            ns = step(tag + '_detail', scroll=1)
            t = ' | '.join(texts(ns))
            res[tag + '_name'] = t[:80]
            res[tag + '_no_error'] = not bool(re.search(r'Unable to load|Could not load|\u062a\u0639\u0630\u0631', t))
        else:
            log('  [%s] detail did not open' % tag)
        key(4); time.sleep(1.5); key(4); time.sleep(2)

    # ---- 2. An antiseptic: the shop's photo on the card, and the shops' dated prices in the sheet ----
    ensure(); time.sleep(1)
    res['b135_betadine_typed'] = type_in_search('Betadine Antiseptic')
    if open_row_by_text('Betadine Antiseptic', 'b135_betadine'):
        time.sleep(6)  # the photo is fetched and decoded off the main thread
        ns = step('b135_betadine_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['b135_betadine_name'] = bool(re.search(r'Betadine', t, re.I))
        # price sheet: the dated shop rows live behind the Price tile
        hit = tap_scroll(r'(?i)^(price|\u0627\u0644\u0633\u0639\u0631)$', tries=12, wait=2)
        res['b135_price_tile'] = bool(hit)
        if hit:
            time.sleep(6)
            ps = step('b135_price_sheet', scroll=1)
            pt = ' | '.join(texts(ps))
            log('  price sheet texts:', pt[:1200])
            res['b135_sheet_has_shop'] = bool(re.search(r'(?i)seif|\u0633\u064a\u0641|lotus|\u0644\u0648\u062a\u0633', pt))
            res['b135_sheet_has_read'] = bool(re.search(r'(?i)Read:|\u0642\u064f\u0631\u0626|\u0642\u0631\u0626', pt))
            res['b135_sheet_no_iso'] = not bool(re.search(r'\d{4}-\d{2}-\d{2}T', pt))
            key(4); time.sleep(2)
    else:
        log('  [betadine] detail did not open')

    # ---- 3. Cache: open once with the network, again without it ----
    _b135_cache_files('b135_online')
    key(4); time.sleep(1.5); key(4); time.sleep(2)
    _b135_net(False)
    ensure(); time.sleep(2)
    res['b135_offline_typed'] = type_in_search('Betadine Antiseptic')
    if open_row_by_text('Betadine Antiseptic', 'b135_cache_offline'):
        time.sleep(5)
        ns = step('b135_cache_offline_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['b135_offline_name'] = bool(re.search(r'Betadine', t, re.I))
        res['b135_offline_no_error'] = not bool(re.search(r'(?i)unable to load|could not load|no internet|offline|\u062a\u0639\u0630\u0631|\u0644\u0627 \u064a\u0648\u062c\u062f \u0627\u062a\u0635\u0627\u0644', t))
    else:
        log('  [cache] the second open did not reach the detail screen')
    _b135_net(True)
    key(4); time.sleep(1.5); key(4); time.sleep(2)

    # ---- 4. Notifications, English then Arabic: a relative time for today, a date for an older row ----
    bar_tap('Notifications', wait=4); dismiss(); time.sleep(1.5)
    n = _b135_notif('b135_notifications')
    res['notif_relative'] = n['relative']; res['notif_dates'] = n['dates']
    res['notif_has_time'] = n['has_time']; res['notif_no_iso'] = n['no_iso']

    try:
        switched = set_arabic_ui()
        res['arabic_switch'] = bool(switched)
        if not switched:
            set_arabic()
        time.sleep(3)
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(10)
        bar_tap('Notifications', wait=5); dismiss(); time.sleep(1.5)
        na = _b135_notif('b135_notifications_ar')
        res['notif_ar_arabic_ui'] = na['arabic_ui']
        res['notif_ar_relative'] = na['relative']
        res['notif_ar_dates'] = na['dates']
        res['notif_ar_has_time'] = na['has_time']
    except Exception as e:
        log('!! arabic notifications step failed', repr(e))
    save_logcat('b135')
    log('  SUMMARY', json.dumps(res, ensure_ascii=False))

if SUITE in ('b135', 'b135b'):
    guard(suite_b135, 'b135')

def suite_b137():
    """The batch's proof set: both dosage-form variants and both price badges in one English pass,
    then everything b135 proves (Betadine photo and shop rows, offline reopen, notification dates)."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    for tag, q, row in (('b137_biocide_detail', 'Kafrosol 2020 Aerosol', 'Kafrosol'),
                        ('b137_medicine_detail', 'Panadol Extra', 'Panadol Extra'),
                        ('b137_cosmetics_detail', 'Hyseac', 'Hyseac')):
        ensure(); time.sleep(1)
        res[tag + '_typed'] = type_in_search(q)
        if open_row_by_text(row, tag):
            time.sleep(4)
            ns = step(tag, scroll=1)
            t = ' | '.join(texts(ns))
            res[tag + '_text'] = t[:220]
        else:
            log('  [%s] detail did not open' % tag)
        key(4); time.sleep(1.5); key(4); time.sleep(2)
    log('  SUMMARY b137', json.dumps(res, ensure_ascii=False))
    suite_b135()

if SUITE in ('b137',):
    guard(suite_b137, 'b137')


def open_row_exact(q, tag, expect=None, avoid=None):
    """Opens the row whose text is exactly q, not the longest match: the catalog has several
    Hyseac rows and only the plain one carries a price, so the largest box is the wrong pick.
    b137c showed the top two result rows swallowing taps, so try every exact row and swipe the
    list between rounds; when expect/avoid are given, only accept a detail page that matches."""
    for round_ in range(3):
        ns = dump()
        fld = next((x for x in ns if 'EditText' in x['cls']), None)
        bottom = fld['b'][3] if fld else 0
        hits = [x for x in ns if (x['text'] or '').strip().lower() == q.strip().lower() and x['b'][1] >= bottom]
        if not hits:
            hits = [x for x in ns if (x['text'] or '').strip().lower() == q.strip().lower()]
        if not hits:
            log('  [no exact row]', tag, 'round', round_)
            swipe_up(0.22); time.sleep(1.5)
            continue
        for h in hits[:6]:
            log('  exact cand', h['text'][:24], h['b'])
        hits.sort(key=lambda x: abs(x['cy'] - 745))
        for t in hits[:4]:
            for (x, y) in ((t['cx'], t['cy']), (t['cx'], min(t['cy'] + 30, t['b'][3]))):
                tapxy(x, y, wait=4)
                s2 = ' | '.join(z['text'] or '' for z in dump())
                if 'Drug details' in s2:
                    if expect and not re.search(expect, s2, re.I):
                        log('  [wrong row]', tag, expect, '|', s2[:90])
                        key(4); time.sleep(1.5)
                        continue
                    if avoid and re.search(avoid, s2, re.I):
                        log('  [avoid row]', tag, avoid, '|', s2[:90])
                        key(4); time.sleep(1.5)
                        continue
                    log('  exact row opened at', x, y, 'box', t['b'])
                    return True
                log('  [tap miss exact]', tag, round_, x, y, '|', s2[:70])
        swipe_up(0.22); time.sleep(1.5)
    return False


PAT_SHOPS = r'(?i)seif|\u0633\u064a\u0641|lotus|\u0644\u0648\u062a\u0633'
PAT_ISO = r'\d{4}-\d{2}-\d{2}T'


def suite_b137c():
    """The two proofs b137 missed: the cosmetics gold price badge on a row that actually carries a
    price (plain Hyseac, 309.00 EGP), and the Betadine price sheet - its tile is labelled
    "Pharmacy prices", which the b135 regex never matched, so the sheet never opened."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    # 0. the glyph itself: the biocide card in the result list, then the detail, so both are on record
    ensure(); time.sleep(1)
    res['icon_typed'] = type_in_search('Kafrosol 2020 Aerosol')
    time.sleep(2)
    ls = step('b137c_biocide_list')
    res['icon_list_text'] = ' | '.join(texts(ls))[:200]
    if open_row_by_text('Kafrosol', 'b137c_biocide_icon'):
        time.sleep(4)
        ds = step('b137c_biocide_icon_detail', scroll=0)
        res['icon_detail_text'] = ' | '.join(texts(ds))[:200]
    else:
        log('  [biocide] detail did not open')
    key(4); time.sleep(1.5); key(4); time.sleep(2)
    ensure(); time.sleep(1)
    res['cos_typed'] = type_in_search('Hyseac')
    if open_row_exact('Hyseac', 'b137c_cosmetics'):
        time.sleep(5)
        ns = step('b137c_cosmetics_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['cos_text'] = t[:300]
        res['cos_badge_309'] = bool(re.search(r'309', t))
        res['cos_badge_egp'] = bool(re.search(r'EGP', t))
    else:
        log('  [cosmetics] detail did not open')
    key(4); time.sleep(1.5); key(4); time.sleep(2)
    ensure(); time.sleep(1)
    res['bet_typed'] = type_in_search('Betadine Antiseptic')
    opened = open_row_by_text('Betadine Antiseptic', 'b137c_betadine')
    if opened:
        time.sleep(6)
        ns = step('b137c_betadine_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['bet_has_name'] = bool(re.search(r'Betadine', t, re.I))
        hit = tap_scroll(r'(?i)^(pharmacy prices|price|\u0627\u0644\u0633\u0639\u0631)$', tries=14, wait=2)
        res['bet_sheet_open'] = bool(hit)
        if hit:
            time.sleep(6)
            ps = step('b137c_price_sheet', scroll=1)
            pt = ' | '.join(texts(ps))
            log('  price sheet texts:', pt[:1200])
            res['bet_sheet_shop'] = bool(re.search(PAT_SHOPS, pt))
            res['bet_sheet_no_iso'] = not bool(re.search(PAT_ISO, pt))
            key(4); time.sleep(2)
    else:
        log('  [betadine] detail did not open')
    log('  SUMMARY b137c', json.dumps(res, ensure_ascii=False))


def suite_b137e():
    """Post-vocabulary-fix proof: product_form_route now carries dosage_form_std = 'Aerosol'
    (Arabic بخاخ ضاغط) with route_std = 'Inhalation' for the 48 biocide rows, so the Kafrosol and
    Raid screens must read Aerosol on the card and in the detail, with the trigger-spray glyph on
    both. Also retries the two b137c misses: the plain Hyseac row's gold price badge and the
    Betadine Antiseptic (85 EGP) price sheet with its Seif/Lotus offers."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    for q, tag, expect, avoid in (
        ('Kafrosol 2020 Aerosol', 'kafrosol', r'Kafrosol', None),
        ('Raid Flying Insect Killer Aerosol', 'raid', r'Raid', None),
    ):
        ensure(); time.sleep(1)
        res[tag + '_typed'] = type_in_search(q)
        time.sleep(2)
        ls = step('b137e_%s_list' % tag)
        lt = ' | '.join(texts(ls))
        res[tag + '_list'] = lt[:220]
        res[tag + '_card_aerosol'] = bool(re.search(r'\bAerosol\b', lt))
        if open_row_exact(q, 'b137e_%s' % tag, expect=expect, avoid=avoid):
            time.sleep(5)
            ds = step('b137e_%s_detail' % tag, scroll=1)
            dt = ' | '.join(texts(ds))
            res[tag + '_detail'] = dt[:300]
            res[tag + '_detail_aerosol'] = bool(re.search(r'\bAerosol\b', dt))
            res[tag + '_detail_inhalation'] = bool(re.search(r'\bInhalation\b', dt))
            res[tag + '_detail_route'] = bool(re.search(r'Route', dt, re.I))
        else:
            log('  [%s] detail did not open' % tag)
        key(4); time.sleep(1.5); key(4); time.sleep(2)
    # cosmetics gold badge on the row that actually carries a price (plain Hyseac, 309.00 EGP)
    ensure(); time.sleep(1)
    res['cos_typed'] = type_in_search('Hyseac')
    time.sleep(2)
    step('b137e_hyseac_list')
    if open_row_exact('Hyseac', 'b137e_hyseac', expect=r'Hyseac', avoid=r'3-Regul|Soin'):
        time.sleep(5)
        ns = step('b137e_hyseac_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['cos_text'] = t[:300]
        res['cos_badge_309'] = bool(re.search(r'309', t))
        res['cos_badge_egp'] = bool(re.search(r'EGP', t))
    else:
        log('  [cosmetics] detail did not open')
    key(4); time.sleep(1.5); key(4); time.sleep(2)
    # Betadine Antiseptic (row 80686, 85 EGP) - the pack that has Seif and Lotus offers
    ensure(); time.sleep(1)
    res['bet_typed'] = type_in_search('Betadine Antiseptic')
    time.sleep(2)
    if open_row_exact('Betadine Antiseptic', 'b137e_betadine', expect=r'Betadine', avoid=r'Litre|Surgical|Scrub|Cleanser'):
        time.sleep(6)
        ns = step('b137e_betadine_detail', scroll=1)
        t = ' | '.join(texts(ns))
        res['bet_text'] = t[:300]
        hit = tap_scroll(r'(?i)^(pharmacy prices|price|\u0627\u0644\u0633\u0639\u0631)$', tries=14, wait=2)
        res['bet_sheet_open'] = bool(hit)
        if hit:
            time.sleep(6)
            ps = step('b137e_price_sheet', scroll=1)
            pt = ' | '.join(texts(ps))
            log('  price sheet texts:', pt[:1400])
            res['bet_sheet_shop'] = bool(re.search(PAT_SHOPS, pt))
            res['bet_sheet_85'] = bool(re.search(r'85', pt))
            key(4); time.sleep(2)
    else:
        log('  [betadine] detail did not open')
    log('  SUMMARY b137e', json.dumps(res, ensure_ascii=False))


def _open_leaflet_section(pat):
    """Scroll the detail page to the leaflet accordion whose header matches pat and open it."""
    for _ in range(7):
        ns = dump()
        hit = [x for x in ns if re.search(pat, (x['text'] or ''), re.I)]
        if hit:
            tapxy(hit[0]['cx'], hit[0]['cy'], wait=3)
            return True
        swipe_up(0.45); time.sleep(1)
    return False


def suite_b137g():
    """Two reproductions on 1.0.142, no fixes. (1) Moa msg 63209990: does the medicine list draw
    the strength chip for Augmentin. (2) Moa msg 63164192: does the Arabic leaflet body still run
    past the card edges - captured at the section he screenshotted, plus the English LTR frame."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    res['aug_typed'] = type_in_search('Augmentin')
    time.sleep(3)
    ns = step('b137g_augmentin_list')
    t = ' | '.join(texts(ns))
    res['aug_text'] = t[:420]
    res['aug_has_mg'] = bool(re.search(r'\d+\s*(mg|mcg|g)\b', t, re.I))
    # English leaflet frame first, while the app is still in English
    key(4); time.sleep(1.5); key(4); time.sleep(2)
    ensure(); time.sleep(1)
    res['yas_en_typed'] = type_in_search('Yasmin')
    time.sleep(3)
    if open_row_exact('Yasmin', 'b137g_yasmin_en', expect=r'Yasmin'):
        time.sleep(5)
        res['yas_en_opened'] = _open_leaflet_section(r'(?i)dosage|how to take|method of use')
        time.sleep(2)
        ns = step('b137g_leaflet_en')
        res['yas_en_text'] = ' | '.join(texts(ns))[:300]
    else:
        log('  [yasmin en] detail did not open')
    # Arabic pass: same product, same section
    set_arabic(); time.sleep(4)
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(9)
    ensure(); time.sleep(2)
    assert_arabic('home_before_yasmin')
    res['yas_ar_typed'] = type_in_search('Yasmin')
    time.sleep(3)
    step('b137g_yasmin_list_ar')
    if open_row_exact('Yasmin', 'b137g_yasmin_ar', expect=r'Yasmin'):
        time.sleep(5)
        res['yas_ar_opened'] = _open_leaflet_section(r'الجرعة')
        time.sleep(2)
        ns = step('b137g_leaflet_ar')
        res['yas_ar_text'] = ' | '.join(texts(ns))[:300]
    else:
        log('  [yasmin ar] detail did not open')
    log('  SUMMARY b137g', json.dumps(res, ensure_ascii=False))


def _search_cards(q, tag):
    """Type q, close the suggestion dropdown with BACK (it sits over the top result rows and eats
    every tap - the cause of the b137c/b137e exact-row misses), then capture the result cards."""
    if not type_in_search(q):
        log('  [%s] type failed' % tag); return None
    time.sleep(2)
    key(4); time.sleep(2)
    return step(tag)


def suite_b137h():
    """The two reproductions again, with the suggestion dropdown closed first: the Augmentin list
    cards on 1.0.142 (does the strength chip draw), and the Yasmin leaflet in English then Arabic."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    ns = _search_cards('Augmentin', 'b137h_augmentin_list')
    t = ' | '.join(texts(ns or []))
    res['aug_text'] = t[:400]
    res['aug_has_mg'] = bool(re.search(r'\d+\s*(mg|mcg|gm|g)\b', t, re.I))
    ns = _search_cards('Yasmin', 'b137h_yasmin_list')
    if open_row_exact('Yasmin', 'b137h_yasmin_en', expect=r'Yasmin'):
        time.sleep(5)
        res['yas_en_opened'] = _open_leaflet_section(r'(?i)dosage|how to take|method of use')
        time.sleep(2)
        ns = step('b137h_leaflet_en')
        res['yas_en_text'] = ' | '.join(texts(ns))[:260]
    else:
        log('  [yasmin en] detail did not open')
    set_arabic(); time.sleep(3)
    adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(9)
    ensure(); time.sleep(2)
    assert_arabic('home_before_yasmin')
    ns = _search_cards('Yasmin', 'b137h_yasmin_list_ar')
    if open_row_exact('Yasmin', 'b137h_yasmin_ar', expect=r'Yasmin'):
        time.sleep(5)
        res['yas_ar_opened'] = _open_leaflet_section(r'الجرعة')
        time.sleep(2)
        ns = step('b137h_leaflet_ar')
        res['yas_ar_text'] = ' | '.join(texts(ns))[:260]
    else:
        log('  [yasmin ar] detail did not open')
    log('  SUMMARY b137h', json.dumps(res, ensure_ascii=False))


def _tap_text(pat, tag, wait=2.5):
    ns = dump()
    h = find(pat, ns)
    if not h:
        log('  [not found]', tag, pat); return False
    tapxy(h['cx'], h['cy'], wait=wait)
    log('  tapped', tag, h['text'][:30], h['cx'], h['cy'])
    return True


def suite_b137i():
    """Leaflet padding, English then Arabic on the same product and the same section, switching
    language with the in-app toggle (the pref write never took, so b137h's Arabic pass ran in English)."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    if not type_in_search('Yasmin'):
        log('!! type failed'); return
    time.sleep(2); key(4); time.sleep(2)
    step('b137i_yasmin_list_en')
    if not open_row_exact('Yasmin', 'b137i_yasmin_en', expect=r'Yasmin'):
        log('  [detail did not open]'); return
    time.sleep(4)
    step('b137i_detail_en_top')
    swipe_up(0.45); time.sleep(2)
    step('b137i_sections_en')
    if _tap_text(r'^Contraindications$', 'section_en'):
        time.sleep(2)
        step('b137i_leaflet_en_top')
        swipe_up(0.4); time.sleep(2)
        step('b137i_leaflet_en_scrolled')
        res['en_leaflet_text'] = ' | '.join(texts(dump()))[:400]
    # Same page, in-app language toggle
    if _tap_text(r'^ع$', 'lang_toggle', wait=4):
        time.sleep(3)
        step('b137i_detail_ar')
        res['ar_ui'] = ' | '.join(texts(dump()))[:300]
        swipe_up(0.3); time.sleep(2)
        step('b137i_sections_ar')
        if _tap_text(r'موانع الاستعمال', 'section_ar'):
            time.sleep(2)
            step('b137i_leaflet_ar_top')
            swipe_up(0.4); time.sleep(2)
            step('b137i_leaflet_ar_scrolled')
            res['ar_leaflet_text'] = ' | '.join(texts(dump()))[:400]
    else:
        log('  [language toggle not found]')
    log('  SUMMARY b137i', json.dumps(res, ensure_ascii=False))


def _scroll_tap(pat, tag, tries=9):
    """Swipe down the detail page until a node whose text matches pat is on screen, then tap it.
    b137i tapped a 'Dosage form' tile instead of the leaflet header because it matched too early."""
    for _ in range(tries):
        ns = dump()
        h = [x for x in ns if re.search(pat, (x['text'] or ''))]
        if h:
            tapxy(h[0]['cx'], h[0]['cy'], wait=3)
            log('  tapped', tag, h[0]['text'][:30], h[0]['cx'], h[0]['cy'])
            return True
        swipe_up(0.4); time.sleep(1.2)
    log('  [not found]', tag, pat); return False


def suite_b137j():
    """Leaflet padding pair on 1.0.142: open Yasmin, expand Contraindications in English, capture it,
    then switch to Arabic with the in-app toggle and expand the same section again."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)
    if not type_in_search('Yasmin'):
        log('!! type failed'); return
    time.sleep(2); key(4); time.sleep(2)
    if not open_row_exact('Yasmin', 'b137j_yasmin_en', expect=r'Yasmin'):
        log('  [detail did not open]'); return
    time.sleep(5)
    if _scroll_tap(r'^Contraindications$', 'section_en'):
        time.sleep(2)
        step('b137j_leaflet_en_top')
        swipe_up(0.35); time.sleep(2)
        ns = step('b137j_leaflet_en_scrolled')
        res['en'] = ' | '.join(texts(ns))[:400]
    scroll_to_top(6); time.sleep(2)
    if _scroll_tap(r'^ع$', 'lang_toggle', tries=3):
        time.sleep(3)
        ns = step('b137j_detail_ar')
        res['ar_ui'] = ' | '.join(texts(ns))[:300]
        if _scroll_tap(r'موانع الاستعمال', 'section_ar'):
            time.sleep(2)
            step('b137j_leaflet_ar_top')
            swipe_up(0.35); time.sleep(2)
            ns = step('b137j_leaflet_ar_scrolled')
            res['ar'] = ' | '.join(texts(ns))[:400]
    else:
        log('  [language toggle not found]')
    log('  SUMMARY b137j', json.dumps(res, ensure_ascii=False))


def _cards_after_search(q, tag):
    """Type the query, let the suggestion list settle, then capture the result cards."""
    if not type_in_search(q):
        log('  [%s] type failed' % tag); return None
    time.sleep(2.5)
    key(4); time.sleep(2)
    return step(tag)


def suite_b138():
    """1.0.143 proof for the batch: strength chips on the local-index path (Augmentin family no longer
    collapses), a drug with no strength shown clean, and the Arabic detail page with no English
    catalog chips left (Imported / Valid)."""
    res = {}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    ns = _cards_after_search('Augmentin', 'b138_augmentin_list')
    t = ' | '.join(texts(ns or []))
    res['aug_has_mg'] = bool(re.search(r'\d+\s*(mg|gm)\b', t, re.I))
    res['aug_cards'] = len(re.findall(r'Augmentin', t))
    swipe_up(0.35); time.sleep(1.5)
    ns2 = step('b138_augmentin_list_scrolled')
    res['aug_scrolled_has_mg'] = bool(re.search(r'\d+\s*(mg|gm)\b', ' | '.join(texts(ns2)), re.I))

    ns = _cards_after_search('Yasmin', 'b138_yasmin_list')
    t = ' | '.join(texts(ns or []))
    res['yas_has_strength'] = bool(re.search(r'0\.03\s*/\s*3\s*mg', t, re.I))

    ns = _cards_after_search('Praziquantel', 'b138_praziquantel_list')
    t = ' | '.join(texts(ns or []))
    res['praz_text'] = t[:260]
    res['praz_has_strength'] = bool(re.search(r'\d+\s*(mg|gm|mcg)\b', t, re.I))

    # Leaflet headings: the English Contraindications lead-in, then the Arabic pair for the same section
    if open_row_exact('Yasmin', 'b138_yasmin_en', expect=r'Yasmin'):
        time.sleep(5)
        if _scroll_tap(r'^Contraindications$', 'section_en'):
            time.sleep(2)
            ns = step('b138_leaflet_en_contra')
            res['en_contra'] = ' | '.join(texts(ns))[:300]
        if _scroll_tap(r'^ع$', 'lang_toggle', tries=3):
            time.sleep(3)
            ns = step('b138_detail_ar_top')
            t = ' | '.join(texts(ns))
            res['ar_top'] = t[:300]
            res['ar_has_imported'] = 'Imported' in t
            res['ar_has_valid'] = bool(re.search(r'\bValid\b', t))
            swipe_up(0.4); time.sleep(2)
            ns = step('b138_detail_ar_manufacturer')
            t = ' | '.join(texts(ns))
            res['ar_manu'] = t[:300]
            res['ar_manu_has_imported'] = 'Imported' in t
            res['ar_manu_has_valid'] = bool(re.search(r'\bValid\b', t))
            # Arabic leaflet headings: his exact contraindications line, then the weeks in the dosage section
            if _scroll_tap(r'موانع الاستعمال', 'section_ar'):
                time.sleep(2)
                ns = step('b138_leaflet_ar_contra')
                res['ar_contra'] = ' | '.join(texts(ns))[:300]
                swipe_up(0.4); time.sleep(2)
                step('b138_leaflet_ar_contra_scrolled')
            scroll_to_top(6); time.sleep(2)
            if _scroll_tap(r'الجرعة وطريقة الاستعمال', 'section_ar_dose'):
                time.sleep(2)
                step('b138_leaflet_ar_dose_top')
                swipe_up(0.5); time.sleep(2)
                ns = step('b138_leaflet_ar_dose_weeks')
                res['ar_dose'] = ' | '.join(texts(ns))[:300]
        else:
            log('  [language toggle not found]')
    else:
        log('  [detail did not open]')
    log('  SUMMARY b138', json.dumps(res, ensure_ascii=False))



# ---------------- suite b139: the whole app, English then Arabic ----------------
B139_SECS = [
    ("Indications", "دواعي الاستعمال"),
    ("Dosage & Administration", "الجرعة وطريقة الاستعمال"),
    ("Contraindications", "موانع الاستعمال"),
    ("Warnings & Precautions", "التحذيرات والاحتياطات"),
    ("Adverse Effects", "الآثار الجانبية"),
    ("Drug Interactions", "التداخلات الدوائية"),
    ("Pregnancy & Lactation", "الحمل والرضاعة"),
    ("Overdose Management", "الجرعة الزائدة وعلاجها"),
    ("Storage & Shelf Life", "الحفظ ومدة الصلاحية"),
    ("Pharmacological Properties", "الخواص الدوائية والفارماكولوجية"),
    ("Composition & Strength", "التركيب والتركيز"),
]


def _b139_try(res, name, fn):
    try:
        return fn()
    except Exception as e:
        log('  !! step failed', name, repr(e))
        res.setdefault('failed', []).append(name)
        try:
            key(4)
        except Exception:
            pass
        return None


def _b139_cards(q, tag, res):
    """suggestion list, then the result cards after BACK closes the dropdown"""
    if not type_in_search(q):
        res.setdefault('miss', []).append(tag + '_type')
        return None, None
    time.sleep(2.5)
    sug = step(tag + '_suggest')
    key(4); time.sleep(2)
    cards = step(tag + '_cards')
    return sug, cards


def _b139_accordion(pat, tag, res, close=True):
    """open one leaflet accordion, capture it, then close it again"""
    if not _scroll_tap(pat, tag + '_hdr', tries=8):
        res.setdefault('miss', []).append(tag)
        return False
    time.sleep(2)
    step(tag + '_open')
    if close:
        scroll_to_top(3); time.sleep(1)
        if _scroll_tap(pat, tag + '_hdr2', tries=8):
            time.sleep(1.5)
            if tag.endswith('_1'):
                step(tag + '_closed')
        else:
            res.setdefault('miss', []).append(tag + '_close')
    return True


def _b139_tab(name, tag):
    try:
        bar_tap(name, wait=4); dismiss(); time.sleep(1.5)
    except Exception as e:
        log('  !! tab failed', name, repr(e))
    return step(tag)


def _b139_detail_walk(prefix, lang, res):
    """one drug detail: top, tiles, prices sheet, alternatives, availability, every accordion"""
    time.sleep(4)
    step(prefix + '_detail_top')
    swipe_up(0.4); time.sleep(2)
    step(prefix + '_detail_tiles')
    # pharmacy prices
    pat_prices = r'^Pharmacy prices$' if lang == 'en' else r'الأسعار في الصيدليات'
    if tap_scroll(pat_prices, wait=3, tries=6):
        ns, waited = wait_for(r'Warehouse offers|Average price|No average|Prices not checked|Could not fetch|No match at this source', tries=30, gap=2.0)
        log('  %s prices ready after %d polls' % (prefix, waited))
        step(prefix + '_prices')
        key(4); time.sleep(2)
    else:
        res.setdefault('miss', []).append(prefix + '_prices')
    # alternatives
    pat_alts = r'^(Alternatives|Same brand)$' if lang == 'en' else r'(البدائل|من نفس الماركة)'
    if tap_scroll(pat_alts, wait=3, tries=6):
        time.sleep(3)
        step(prefix + '_alternatives')
        key(4); time.sleep(2)
    else:
        res.setdefault('miss', []).append(prefix + '_alternatives')
    # availability
    pat_av = r'^Availability$' if lang == 'en' else r'^التوفر$'
    if tap_scroll(pat_av, wait=3, tries=6):
        time.sleep(2)
        step(prefix + '_availability')
        key(4); time.sleep(2)
    else:
        res.setdefault('miss', []).append(prefix + '_availability')
    # every leaflet accordion, opened and closed
    scroll_to_top(4); time.sleep(1)
    for i, (en, ar) in enumerate(B139_SECS):
        title = en if lang == 'en' else ar
        pat = r'^%s$' % re.escape(title)
        _b139_accordion(pat, '%s_sec%d_%s' % (prefix, i, title.split()[0]), res, close=True)
    # his line: the contraindications lead-in, opened and scrolled
    pat_contra = r'^Contraindications$' if lang == 'en' else r'موانع الاستعمال'
    if _scroll_tap(pat_contra, prefix + '_his_line', tries=8):
        time.sleep(2)
        step(prefix + '_his_line_top')
        swipe_up(0.35); time.sleep(2)
        step(prefix + '_his_line_scrolled')


def suite_b139():
    """The wide pass on 1.0.145: the three fixes proven, then the app walked the way he walks it,
    English and Arabic, capturing every screen that could look broken."""
    res = {'miss': [], 'failed': []}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    # ---------- the three fixes ----------
    def _fixes():
        sug, cards = _b139_cards('Augmentin', 'b139_en_augmentin', res)
        t = ' | '.join(texts(cards or []))
        res['aug_mg'] = bool(re.search(r'\d+\s*(mg|gm)\b', t, re.I))
        res['aug_cards'] = len(re.findall('Augmentin', t))
        res['aug_text'] = t[:240]
        swipe_up(0.3); time.sleep(1.5)
        t2 = ' | '.join(texts(step('b139_en_augmentin_scrolled')))
        res['aug_scrolled_mg'] = bool(re.search(r'\d+\s*(mg|gm)\b', t2, re.I))
        sug, cards = _b139_cards('Yasmin', 'b139_en_yasmin', res)
        t = ' | '.join(texts(cards or []))
        res['yas_strength'] = bool(re.search(r'0\.03\s*/\s*3\s*mg', t, re.I))
        res['yas_text'] = t[:240]
        sug, cards = _b139_cards('Praziquantel', 'b139_en_praziquantel', res)
        t = ' | '.join(texts(cards or []))
        res['praz_text'] = t[:240]
        res['praz_strength'] = bool(re.search(r'\d+\s*(mg|gm|mcg)\b', t, re.I))
    _b139_try(res, 'fixes', _fixes)

    # ---------- the rest of the app in English ----------
    def _drug_detail_en():
        sug, cards = _b139_cards('Yasmin', 'b139_en_detail_search', res)
        if not open_row_exact('Yasmin', 'b139_en_detail', expect=r'Yasmin'):
            res['miss'].append('en_detail_open'); return
        _b139_detail_walk('b139_en', 'en', res)
    _b139_try(res, 'drug_detail_en', _drug_detail_en)

    def _cos_detail_en():
        sug, cards = _b139_cards('Hyseac', 'b139_en_cos_search', res)
        t = ' | '.join(texts(cards or []))
        res['cos_cards'] = t[:240]
        if not open_row_exact('Hyseac', 'b139_en_cos', expect=r'Hyseac'):
            res['miss'].append('en_cos_open'); return
        time.sleep(4)
        step('b139_en_cos_top')
        swipe_up(0.4); time.sleep(2)
        step('b139_en_cos_tiles')
        if tap_scroll(r'^(Pharmacy prices)$', wait=3, tries=6):
            wait_for(r'Warehouse offers|Average price|No average|not checked|Could not fetch', tries=25, gap=2.0)
            step('b139_en_cos_prices')
            key(4); time.sleep(2)
        else:
            res['miss'].append('en_cos_prices')
    _b139_try(res, 'cos_detail_en', _cos_detail_en)

    def _biocide_en():
        sug, cards = _b139_cards('Raid', 'b139_en_biocide_search', res)
        t = ' | '.join(texts(cards or []))
        res['bio_cards'] = t[:240]
        if cards and re.search(r'(?i)raid', t):
            h = find(r'(?i)raid', cards)
            if h:
                tapxy(h['cx'], h['cy'], wait=4)
                time.sleep(3)
                step('b139_en_biocide_top')
                swipe_up(0.4); time.sleep(2)
                step('b139_en_biocide_tiles')
        else:
            res['miss'].append('en_biocide_row')
    _b139_try(res, 'biocide_en', _biocide_en)

    def _tabs_en():
        _b139_tab('Reminders', 'b139_en_reminders')
        if tap_scroll(r'(Add|New|إضافة|\+)', wait=3, tries=4):
            time.sleep(2)
            step('b139_en_reminder_add')
            key(4); time.sleep(2)
        else:
            res['miss'].append('en_reminder_add')
        _b139_tab('Notifications', 'b139_en_notifications')
        _b139_tab('talk', 'b139_en_talk')
        swipe_up(0.5); time.sleep(2)
        step('b139_en_talk_scrolled')
        _b139_tab('Settings', 'b139_en_settings')
        if tap_scroll(r'(حسابي|My account|Profile|Dr\. QA Test|moatazyounes96)', wait=3, tries=5):
            time.sleep(3)
            step('b139_en_profile')
        else:
            res['miss'].append('en_profile')
        _b139_tab('Medicines', 'b139_en_home')
    _b139_try(res, 'tabs_en', _tabs_en)

    # ---------- the same walk in Arabic ----------
    def _arabic():
        set_arabic(); time.sleep(3)
        adb('shell', 'monkey', '-p', PKG, '-c', 'android.intent.category.LAUNCHER', '1'); time.sleep(9)
        assert_arabic('b139_ar_home')
        ensure(); time.sleep(2)
        step('b139_ar_home')
        sug, cards = _b139_cards('Augmentin', 'b139_ar_augmentin', res)
        t = ' | '.join(texts(cards or []))
        res['ar_aug_mg'] = bool(re.search(r'\d+\s*(mg|gm)\b', t, re.I))
        res['ar_aug_text'] = t[:240]
        sug, cards = _b139_cards('Yasmin', 'b139_ar_yasmin', res)
        if not open_row_exact('Yasmin', 'b139_ar_detail', expect=r'Yasmin'):
            res['miss'].append('ar_detail_open'); return
        time.sleep(4)
        step('b139_ar_detail_top')
        t = ' | '.join(texts(dump()))
        res['ar_has_imported'] = 'Imported' in t
        res['ar_has_valid'] = bool(re.search(r'\bValid\b', t))
        swipe_up(0.4); time.sleep(2)
        step('b139_ar_detail_tiles')
        t = ' | '.join(texts(dump()))
        res['ar_tiles_imported'] = 'Imported' in t
        res['ar_tiles_valid'] = bool(re.search(r'\bValid\b', t))
        if tap_scroll(r'الأسعار في الصيدليات', wait=3, tries=6):
            wait_for(r'عروض المستودعات|متوسط السعر|لم يتم|تعذر', tries=25, gap=2.0)
            step('b139_ar_prices')
            key(4); time.sleep(2)
        else:
            res['miss'].append('ar_prices')
        _b139_accordion(r'موانع الاستعمال', 'b139_ar_sec_contra', res, close=True)
        _b139_accordion(r'الجرعة وطريقة الاستعمال', 'b139_ar_sec_dose', res, close=True)
        _b139_accordion(r'الآثار الجانبية', 'b139_ar_sec_adverse', res, close=True)
        _b139_accordion(r'الحمل والرضاعة', 'b139_ar_sec_preg', res, close=True)
        # his circled line, at the same scroll he screenshotted
        if _scroll_tap(r'موانع الاستعمال', 'b139_ar_his_line', tries=8):
            time.sleep(2)
            step('b139_ar_his_line_top')
            swipe_up(0.3); time.sleep(2)
            step('b139_ar_his_line_scrolled')
        _b139_tab('Reminders', 'b139_ar_reminders')
        _b139_tab('Notifications', 'b139_ar_notifications')
        _b139_tab('talk', 'b139_ar_talk')
        _b139_tab('Settings', 'b139_ar_settings')
        if tap_scroll(r'(حسابي|الملف|Dr\. QA Test)', wait=3, tries=5):
            time.sleep(3)
            step('b139_ar_profile')
        else:
            res['miss'].append('ar_profile')
    _b139_try(res, 'arabic', _arabic)

    log('  SUMMARY b139', json.dumps(res, ensure_ascii=False))



# ---------------- suite b139b: the parts b139 could not reach ----------------
def _b139b_tab(name, tag):
    """bar_tap alone: b139 pressed BACK after each tab and walked itself back to the search screen."""
    try:
        bar_tap(name, wait=5)
    except Exception as e:
        log('  !! tab failed', name, repr(e))
    time.sleep(2)
    return step(tag)


def _b139b_section(pat, tag, res):
    scroll_to_top(6); time.sleep(1.5)
    if not _scroll_tap(pat, tag + '_hdr', tries=10):
        res.setdefault('miss', []).append(tag)
        return False
    time.sleep(2)
    step(tag + '_top')
    swipe_up(0.35); time.sleep(2)
    step(tag + '_scrolled')
    return True


def suite_b139b():
    """1.0.146, the half of the wide pass that b139 missed: Moa's contraindications line in both
    languages, the four bottom tabs and the profile, the reminder form, the biocide detail, and the
    Arabic UI through the in-app toggle (the pref write cannot work on a release APK)."""
    res = {'miss': [], 'failed': []}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    def _en():
        _b139_cards('Yasmin', 'b139b_en_search', res)
        if not open_row_exact('Yasmin', 'b139b_en_detail', expect=r'Yasmin'):
            res['miss'].append('en_detail'); return
        time.sleep(4)
        step('b139b_en_detail_top')
        _b139b_section(r'^Contraindications$', 'b139b_en_his_line', res)
    _b139_try(res, 'en', _en)

    def _tabs():
        _b139b_tab('Reminders', 'b139b_en_reminders')
        if tap_scroll(r'(Add reminder|Add|New reminder|إضافة|^\+$)', wait=3, tries=5):
            time.sleep(2)
            step('b139b_en_reminder_form')
            key(4); time.sleep(2)
        else:
            res['miss'].append('en_reminder_form')
        _b139b_tab('Notifications', 'b139b_en_notifications')
        _b139b_tab('talk', 'b139b_en_talk')
        swipe_up(0.45); time.sleep(2)
        step('b139b_en_talk_scrolled')
        _b139b_tab('Settings', 'b139b_en_settings')
        if tap_scroll(r'(حسابي|My account|Profile|Dr\. QA Test|moatazyounes96)', wait=3, tries=6):
            time.sleep(3)
            step('b139b_en_profile')
            swipe_up(0.4); time.sleep(2)
            step('b139b_en_profile_scrolled')
        else:
            res['miss'].append('en_profile')
    _b139_try(res, 'tabs', _tabs)

    def _biocide():
        _b139_tab('Medicines', 'b139b_en_home')
        _b139_cards('Raid', 'b139b_en_raid_search', res)
        if open_row_exact('Raid Flying Insect Killer Aerosol', 'b139b_en_raid', expect=r'Raid'):
            time.sleep(4)
            step('b139b_en_raid_top')
            swipe_up(0.4); time.sleep(2)
            step('b139b_en_raid_tiles')
        else:
            res['miss'].append('en_raid_detail')
    _b139_try(res, 'biocide', _biocide)

    def _arabic():
        _b139_tab('Medicines', 'b139b_ar_before')
        if not _tap_text(r'^ع$', 'lang_toggle', wait=5):
            res['miss'].append('ar_toggle'); return
        time.sleep(4)
        ensure(); time.sleep(2)
        ns = step('b139b_ar_home')
        t = ' | '.join(texts(ns))
        res['ar_home_english_left'] = bool(re.search(r'What are you looking for|RECENT SEARCHES|OFFICIAL EDA', t))
        res['ar_home_sample'] = t[:200]
        _b139_cards('Yasmin', 'b139b_ar_search', res)
        if not open_row_exact('Yasmin', 'b139b_ar_detail', expect=r'Yasmin'):
            res['miss'].append('ar_detail'); return
        time.sleep(4)
        ns = step('b139b_ar_detail_top')
        t = ' | '.join(texts(ns))
        res['ar_detail_english_left'] = bool(re.search(r'\bImported\b|\bValid\b|Drug details|Pharmacy prices', t))
        res['ar_detail_sample'] = t[:260]
        _b139b_section(r'موانع الاستعمال', 'b139b_ar_his_line', res)
        _b139b_section(r'الجرعة وطريقة الاستعمال', 'b139b_ar_dose', res)
        scroll_to_top(6); time.sleep(1.5)
        if tap_scroll(r'الأسعار في الصيدليات', wait=3, tries=8):
            wait_for(r'عروض المستودعات|متوسط السعر|لم يتم|تعذر|لا يوجد', tries=25, gap=2.0)
            step('b139b_ar_prices')
            key(4); time.sleep(2)
        else:
            res['miss'].append('ar_prices')
        _b139b_tab('Reminders', 'b139b_ar_reminders')
        _b139b_tab('Notifications', 'b139b_ar_notifications')
        _b139b_tab('talk', 'b139b_ar_talk')
        _b139b_tab('Settings', 'b139b_ar_settings')
        if tap_scroll(r'(حسابي|الملف|Dr\. QA Test)', wait=3, tries=6):
            time.sleep(3)
            step('b139b_ar_profile')
        else:
            res['miss'].append('ar_profile')
    _b139_try(res, 'arabic', _arabic)

    log('  SUMMARY b139b', json.dumps(res, ensure_ascii=False))



# ---------------- suite b139c: the bottom tabs, the profile, and the Arabic half ----------------
def _b139c_to_bar(res=None):
    """Leave any detail screen first: a detail page has no bottom bar, so a bar tap there does nothing."""
    for _ in range(5):
        ns = dump()
        t = ' '.join(((x['text'] or '') + ' ' + (x['desc'] or '')) for x in ns)
        if re.search(r'(Medicines|الأدوية)', t) and re.search(r'(Settings|الإعدادات)', t):
            return True
        key(4); time.sleep(1.5)
    if res is not None:
        res.setdefault('miss', []).append('to_bar')
    return False


def _b139c_tab(name, tag):
    _b139c_to_bar()
    try:
        bar_tap(name, wait=5)
    except Exception as e:
        log('  !! tab failed', name, repr(e))
    time.sleep(2)
    return step(tag)


def _b139c_switch_arabic(res):
    _b139c_to_bar()
    for pat in (r'^ع$', r'^ع\s*$', r'ع'):
        if _tap_text(pat, 'lang_toggle', wait=5):
            time.sleep(4)
            ns = dump()
            t = ' '.join((x['text'] or '') for x in ns)
            if not re.search(r'What are you looking for|RECENT SEARCHES', t):
                res['ar_switched'] = True
                res['ar_home'] = t[:200]
                return True
    res['ar_switched'] = False
    res.setdefault('miss', []).append('ar_toggle')
    return False


def suite_b139c():
    """1.0.146: the bottom tabs and the profile from a main screen (b139b tried them from a detail
    page, which has no bottom bar), and the Arabic half through the in-app toggle."""
    res = {'miss': [], 'failed': []}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    def _tabs():
        _b139c_tab('Reminders', 'b139c_en_reminders')
        if tap_scroll(r'(Add reminder|New reminder|Add|\+)', wait=3, tries=5):
            time.sleep(2)
            step('b139c_en_reminder_form')
            _b139c_to_bar()
        else:
            res['miss'].append('en_reminder_form')
        _b139c_tab('Notifications', 'b139c_en_notifications')
        _b139c_tab('talk', 'b139c_en_talk')
        swipe_up(0.45); time.sleep(2)
        step('b139c_en_talk_scrolled')
        _b139c_tab('Settings', 'b139c_en_settings')
        swipe_up(0.4); time.sleep(2)
        step('b139c_en_settings_scrolled')
        if tap_scroll(r'(حسابي|My account|Profile|Dr\. QA Test|moatazyounes96)', wait=3, tries=6):
            time.sleep(3)
            step('b139c_en_profile')
            swipe_up(0.4); time.sleep(2)
            step('b139c_en_profile_scrolled')
        else:
            res['miss'].append('en_profile')
        _b139c_to_bar()
        _b139c_tab('Medicines', 'b139c_en_home')
    _b139_try(res, 'tabs', _tabs)

    def _arabic():
        if not _b139c_switch_arabic(res):
            return
        step('b139c_ar_home')
        _b139_cards('Yasmin', 'b139c_ar_search', res)
        if not open_row_exact('Yasmin', 'b139c_ar_detail', expect=r'Yasmin'):
            res['miss'].append('ar_detail'); return
        time.sleep(4)
        ns = step('b139c_ar_detail_top')
        t = ' | '.join(texts(ns))
        res['ar_detail_english_left'] = bool(re.search(r'\bImported\b|\bValid\b|Drug details|Pharmacy prices', t))
        res['ar_detail_sample'] = t[:260]
        scroll_to_top(6); time.sleep(1.5)
        if _scroll_tap(r'موانع الاستعمال', 'b139c_ar_his_line', tries=10):
            time.sleep(2)
            step('b139c_ar_his_line_top')
            swipe_up(0.3); time.sleep(2)
            step('b139c_ar_his_line_scrolled')
        else:
            res['miss'].append('ar_his_line')
        scroll_to_top(6); time.sleep(1.5)
        if _scroll_tap(r'الجرعة وطريقة الاستعمال', 'b139c_ar_dose', tries=10):
            time.sleep(2)
            step('b139c_ar_dose_top')
            swipe_up(0.35); time.sleep(2)
            step('b139c_ar_dose_scrolled')
        else:
            res['miss'].append('ar_dose')
        scroll_to_top(6); time.sleep(1.5)
        if tap_scroll(r'الأسعار في الصيدليات', wait=3, tries=8):
            wait_for(r'عروض المستودعات|متوسط السعر|لم يتم|تعذر|لا يوجد', tries=25, gap=2.0)
            step('b139c_ar_prices')
            _b139c_to_bar()
        else:
            res['miss'].append('ar_prices')
        _b139c_tab('Reminders', 'b139c_ar_reminders')
        _b139c_tab('Notifications', 'b139c_ar_notifications')
        _b139c_tab('talk', 'b139c_ar_talk')
        _b139c_tab('Settings', 'b139c_ar_settings')
        if tap_scroll(r'(حسابي|الملف|Dr\. QA Test)', wait=3, tries=6):
            time.sleep(3)
            step('b139c_ar_profile')
        else:
            res['miss'].append('ar_profile')
    _b139_try(res, 'arabic', _arabic)

    log('  SUMMARY b139c', json.dumps(res, ensure_ascii=False))



# ---------------- suite b139d: the Arabic detail page and the Arabic tabs ----------------
def _b139d_open_ar(name, tag):
    """open_row_exact looks for the English 'Drug details' header, so it cannot open a row in Arabic."""
    for round_ in range(3):
        ns = dump()
        hits = [x for x in ns if (x['text'] or '').strip() == name]
        hits.sort(key=lambda x: x['cy'])
        for h in hits[:3]:
            tapxy(h['cx'], h['cy'], wait=4)
            t = ' '.join((z['text'] or '') for z in dump())
            if re.search(r'تفاصيل|المادة الفعالة|الأسعار في الصيدليات|موانع الاستعمال', t):
                log('  opened arabic detail at', h['cx'], h['cy'])
                return True
            key(4); time.sleep(1.5)
        swipe_up(0.2); time.sleep(1.5)
    log('  [no arabic row]', tag)
    return False


def suite_b139d():
    """1.0.146 in Arabic: the detail page, his contraindications line, the dose section, the prices
    sheet and the four tabs."""
    res = {'miss': [], 'failed': []}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    if not _b139c_switch_arabic(res):
        log('!! could not switch to Arabic'); return
    step('b139d_ar_home')
    _b139_cards('Yasmin', 'b139d_ar_search', res)

    def _detail():
        if not _b139d_open_ar('ياسمين', 'b139d'):
            res['miss'].append('ar_detail'); return
        time.sleep(4)
        ns = step('b139d_ar_detail_top')
        t = ' | '.join(texts(ns))
        res['ar_detail_english_left'] = bool(re.search(r'\bImported\b|\bValid\b|Drug details|Pharmacy prices|Film-coated|Active ingredients', t))
        res['ar_detail_sample'] = t[:300]
        swipe_up(0.4); time.sleep(2)
        step('b139d_ar_detail_tiles')
        scroll_to_top(6); time.sleep(1.5)
        if _scroll_tap(r'موانع الاستعمال', 'b139d_ar_his_line', tries=10):
            time.sleep(2)
            step('b139d_ar_his_line_top')
            swipe_up(0.3); time.sleep(2)
            step('b139d_ar_his_line_scrolled')
        else:
            res['miss'].append('ar_his_line')
        scroll_to_top(6); time.sleep(1.5)
        if _scroll_tap(r'الجرعة وطريقة الاستعمال', 'b139d_ar_dose', tries=10):
            time.sleep(2)
            step('b139d_ar_dose_top')
            swipe_up(0.35); time.sleep(2)
            step('b139d_ar_dose_scrolled')
        else:
            res['miss'].append('ar_dose')
        scroll_to_top(6); time.sleep(1.5)
        if tap_scroll(r'الأسعار في الصيدليات', wait=3, tries=8):
            wait_for(r'عروض المستودعات|متوسط السعر|لم يتم|تعذر|لا يوجد', tries=25, gap=2.0)
            step('b139d_ar_prices')
        else:
            res['miss'].append('ar_prices')
    _b139_try(res, 'detail', _detail)

    def _tabs():
        _b139c_to_bar(res)
        _b139c_tab('Reminders', 'b139d_ar_reminders')
        _b139c_tab('Notifications', 'b139d_ar_notifications')
        _b139c_tab('talk', 'b139d_ar_talk')
        _b139c_tab('Settings', 'b139d_ar_settings')
        if tap_scroll(r'(حسابي|الملف|Dr\. QA Test)', wait=3, tries=6):
            time.sleep(3)
            step('b139d_ar_profile')
        else:
            res['miss'].append('ar_profile')
    _b139_try(res, 'tabs', _tabs)

    log('  SUMMARY b139d', json.dumps(res, ensure_ascii=False))



# ---------------- suite b139e: the Arabic detail reached the way it worked before - open in English, then toggle ----------------
def _b139e_tab(name, tag):
    _b139c_to_bar()
    try:
        bar_tap(name, wait=6)
    except Exception as e:
        log('  !! tab failed', name, repr(e))
    time.sleep(4)
    return step(tag)


def suite_b139e():
    """1.0.146 Arabic detail and leaflet: open Yasmin in English, then switch language with the
    in-app toggle on the detail page itself (the route b137i and b138 proved), and capture the
    Arabic tabs with a longer settle so each frame shows its own screen."""
    res = {'miss': [], 'failed': []}
    if not launch():
        log('!! launch failed'); return
    if not login_qa():
        log('!! login failed'); return
    ensure(); time.sleep(2)

    def _detail():
        _b139_cards('Yasmin', 'b139e_en_search', res)
        if not open_row_exact('Yasmin', 'b139e_en_detail', expect=r'Yasmin'):
            res['miss'].append('en_detail'); return
        time.sleep(4)
        step('b139e_en_detail_top')
        if not _tap_text(r'^ع$', 'lang_toggle', wait=6):
            res['miss'].append('toggle'); return
        time.sleep(4)
        ns = step('b139e_ar_detail_top')
        t = ' | '.join(texts(ns))
        res['ar_detail_english_left'] = bool(re.search(r'\bImported\b|\bValid\b|Drug details|Pharmacy prices|Active ingredients|Film-coated', t))
        res['ar_detail_sample'] = t[:300]
        swipe_up(0.4); time.sleep(2)
        step('b139e_ar_detail_tiles')
        scroll_to_top(6); time.sleep(1.5)
        if _scroll_tap(r'موانع الاستعمال', 'b139e_ar_his_line', tries=10):
            time.sleep(2)
            step('b139e_ar_his_line_top')
            swipe_up(0.3); time.sleep(2)
            step('b139e_ar_his_line_scrolled')
        else:
            res['miss'].append('ar_his_line')
        scroll_to_top(6); time.sleep(1.5)
        if _scroll_tap(r'الجرعة وطريقة الاستعمال', 'b139e_ar_dose', tries=10):
            time.sleep(2)
            step('b139e_ar_dose_top')
            swipe_up(0.35); time.sleep(2)
            step('b139e_ar_dose_scrolled')
        else:
            res['miss'].append('ar_dose')
        scroll_to_top(6); time.sleep(1.5)
        if tap_scroll(r'الأسعار في الصيدليات', wait=3, tries=8):
            wait_for(r'عروض المستودعات|متوسط السعر|لم يتم|تعذر|لا يوجد', tries=25, gap=2.0)
            step('b139e_ar_prices')
        else:
            res['miss'].append('ar_prices')
    _b139_try(res, 'detail', _detail)

    def _tabs():
        _b139e_tab('Reminders', 'b139e_ar_reminders')
        _b139e_tab('Notifications', 'b139e_ar_notifications')
        _b139e_tab('talk', 'b139e_ar_talk')
        _b139e_tab('Settings', 'b139e_ar_settings')
        if tap_scroll(r'(حسابي|الملف|Dr\. QA Test)', wait=3, tries=6):
            time.sleep(3)
            step('b139e_ar_profile')
        else:
            res['miss'].append('ar_profile')
    _b139_try(res, 'tabs', _tabs)

    log('  SUMMARY b139e', json.dumps(res, ensure_ascii=False))


if SUITE == 'b139e':
    guard(suite_b139e, 'b139e')

if SUITE == 'b139d':
    guard(suite_b139d, 'b139d')

if SUITE == 'b139c':
    guard(suite_b139c, 'b139c')

if SUITE == 'b139b':
    guard(suite_b139b, 'b139b')

if SUITE == 'b139':
    guard(suite_b139, 'b139')

if SUITE in ('b137c', 'b137e', 'b137g', 'b137h', 'b137i', 'b137j', 'b138'):
    guard({'b137c': suite_b137c, 'b137e': suite_b137e, 'b137g': suite_b137g, 'b137h': suite_b137h,
           'b137i': suite_b137i, 'b137j': suite_b137j, 'b138': suite_b138}[SUITE], SUITE)
