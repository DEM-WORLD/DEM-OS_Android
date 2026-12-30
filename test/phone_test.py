"""Uses DEM//OS on an emulator: first as an upright phone with a camera hole, then as a sideways 16:9 handheld."""
import base64, io, json, os, re, subprocess, time

PKG = 'com.dem.os'
os.makedirs('results', exist_ok=True)
results = []


def adb(*a, t=60):
    try:
        return subprocess.run(['adb', *a], capture_output=True, text=True, timeout=t, errors='replace').stdout
    except subprocess.TimeoutExpired:
        return ''


def sh(c, t=60):
    return adb('shell', c, t=t)


def check(name, ok, more=''):
    results.append(bool(ok))
    print(('ok   ' if ok else 'FAIL ') + name + (f'   [{more}]' if more else ''), flush=True)


def shot(n):
    from PIL import Image
    b = subprocess.run(['adb', 'exec-out', 'screencap', '-p'], capture_output=True, timeout=60).stdout
    open(f'results/{n}.png', 'wb').write(b)
    im = Image.open(io.BytesIO(b)).convert('RGB')
    im.thumbnail((760, 760))
    o = io.BytesIO()
    im.save(o, 'JPEG', quality=72)
    print('SHOT', n, base64.b64encode(o.getvalue()).decode(), flush=True)


def log():
    return adb('logcat', '-d', '-v', 'raw', '-s', 'DEMOS:*')


def state():
    s = re.findall(r'one: state (\{.*\})', log())
    return json.loads(s[-1]) if s else {}


def front():
    m = re.search(r'topResumedActivity=.*? (\S+/\S+)', sh('dumpsys activity activities'))
    return m[1] if m else ''


def until(f, t=30, step=.7):
    end = time.time() + t
    while time.time() < end:
        try:
            if f():
                return True
        except Exception:
            pass
        time.sleep(step)
    return False


def key(k, wait=1.0):
    sh(f'input keyevent {k}')
    time.sleep(wait)


def calm():
    for _ in range(14):
        if float(sh('cat /proc/loadavg').split()[0] or 9) < 5:
            return
        time.sleep(5)


HOME, BACK, UP, DOWN, LEFT, RIGHT = 3, 4, 19, 20, 21, 22
A, B, X, Y, START = 96, 97, 99, 100, 108
adb('root'); time.sleep(4); adb('wait-for-device')
sh('setprop log.tag.DEMOS VERBOSE')
sh('settings put secure immersive_mode_confirmations confirmed')
sh('settings put system screen_off_timeout 1800000')
sh('cmd overlay enable com.android.internal.display.cutout.emulation.tall'); time.sleep(3)
print(adb('install', '-r', '-g', 'app/build/outputs/apk/release/app-release.apk', t=180).strip())
sh('cmd role add-role-holder android.app.role.HOME ' + PKG)
adb('logcat', '-c')
for _ in range(6):                              # a slow emulator takes a moment to change home apps
    key(HOME, 2)
    if until(lambda: PKG in front(), 12):
        break
    sh('cmd role add-role-holder android.app.role.HOME ' + PKG)
check('it becomes the home app', PKG in front(), front())
check('the menu starts', until(lambda: 'one: ready' in log(), 90))
until(lambda: state().get('shape'), 40); calm(); time.sleep(4)
s = state()
check('an upright phone gets the tall layout', s.get('tall') and s.get('stack'), s)
check('touch mode, because there is no controller', s.get('touch'), s)
shot('01-phone')
w, h = map(int, re.findall(r'(\d+)x(\d+)', sh('wm size'))[-1])
row = h * .515                                   # the first line of icons

# a first start: nothing on home, everything in All apps
check('the home starts empty, with every app in All apps', s.get('on') == 0 and s.get('off', 0) > 5 and s.get('nb'), {k: s.get(k) for k in ('on', 'off', 'nb')})
sh(f'input swipe {w * .5:.0f} {h * .85:.0f} {w * .5:.0f} {h * .6:.0f} 180')
check('swipe up opens All apps', until(lambda: state().get('all'), 12), state().get('all')); time.sleep(1.5); shot('16-all-apps')
sh(f'input swipe {w * .3:.0f} {row:.0f} {w * .3:.0f} {row:.0f} 900')
check('holding an app there asks what to do', until(lambda: state().get('sheet'), 12)); time.sleep(1.2); shot('17-hold')
key(A); check('and puts it on home', until(lambda: state().get('on') == 1, 12), state().get('on'))
key(BACK); until(lambda: not state().get('all'), 10); time.sleep(1); shot('18-one-on-home')
sh(f'input swipe {w * .15:.0f} {row:.0f} {w * .15:.0f} {row:.0f} 900'); until(lambda: state().get('sheet'), 12); time.sleep(1)
for _ in range(6):                               # Take off home, wherever it is in the list
    key(DOWN, .4)
key(UP, .4)
shot('19-options'); key(BACK); time.sleep(1)
sh('am force-stop ' + PKG); sh('pm clear ' + PKG); sh('cmd role add-role-holder android.app.role.HOME ' + PKG); adb('logcat', '-c'); key(HOME)
until(lambda: state().get('nb'), 90); calm(); time.sleep(4)
nb = state().get('nb') or [0, 0]
sh(f'input tap {nb[0]} {nb[1]}')
check('"Put them all here" fills the home', until(lambda: state().get('off') == 0 and state().get('on', 0) > 5, 15), {k: state().get(k) for k in ('on', 'off')})
time.sleep(2); shot('20-all-on-home')

sh(f'input tap {w * .15:.0f} {row:.0f}')
check('one tap opens an app', until(lambda: PKG not in front(), 25), front())
time.sleep(2); shot('02-app')
key(HOME)
check('Home comes back to the menu', until(lambda: PKG in front(), 20), front())
check('the menu knows the app is closed', until(lambda: not state()['run']['top'], 15), state())
time.sleep(1.5); shot('03-back')
sh(f'input swipe {w * .5:.0f} {h * .2:.0f} {w * .5:.0f} {h * .5:.0f} 180'); time.sleep(2)
check('swipe down opens notifications', until(lambda: 'NotificationShade' in sh('dumpsys window displays | grep mCurrentFocus'), 10), sh('dumpsys window displays | grep mCurrentFocus').strip()[:200])
key(BACK); sh('cmd statusbar collapse'); time.sleep(1.5)
sh(f'input swipe {w * .5:.0f} {h * .85:.0f} {w * .5:.0f} {h * .6:.0f} 180')
check('swipe up opens All apps again', until(lambda: state().get('all'), 10), state())
time.sleep(1.2); shot('04-search')
key(BACK)
check('Back closes it', until(lambda: not state().get('all'), 10), state())
sh(f'input swipe {w * .15:.0f} {row:.0f} {w * .15:.0f} {row:.0f} 900')
check('holding an icon opens its options', until(lambda: state().get('sheet'), 10), state())
time.sleep(1.2); shot('05-options'); key(BACK)
key(START); check('settings open', until(lambda: state().get('set') == 'home', 15), state()); time.sleep(1.5); shot('06-settings'); key(BACK)

lost = 0
for i in range(10):
    sh('am start -W -a android.settings.' + ('SETTINGS' if i % 2 else 'WIFI_SETTINGS') + ' -f 0x10000000'); time.sleep(.6 + i % 3)
    key(HOME, .4)
    lost += not until(lambda: PKG in front(), 15)
check('Home works 10 more times', not lost, f'{lost} missed')
key(223); time.sleep(3); key(224); time.sleep(1); sh('wm dismiss-keyguard'); time.sleep(3)
n = state().get('sel'); key(DOWN); key(RIGHT)
check('it works after sleep', until(lambda: state().get('sel') != n, 12), state())

# shaped like an Odin: 1920x1080, wide
sh('wm size 1920x1080'); sh('wm density 340'); time.sleep(6)
key(HOME); calm()
check('a wide screen gets the side by side layout', until(lambda: state().get('stack') is False, 40), state())
time.sleep(5); shot('07-handheld')
n = state().get('sel'); key(RIGHT); key(DOWN)
check('the D-pad moves the menu', until(lambda: state().get('sel') != n, 12), state())
key(A)
check('A opens an app or folder', until(lambda: PKG not in front() or state().get('set') or state().get('dir'), 25), front())
time.sleep(1); key(HOME); until(lambda: PKG in front(), 20); time.sleep(1); key(HOME); time.sleep(1.5)
key(Y); check('Y opens the controls', until(lambda: state().get('sheet'), 12), state()); time.sleep(1.2); shot('08-controls'); key(B)
time.sleep(1); shot('09-handheld-end')
sh('wm size reset'); sh('wm density reset'); time.sleep(6); key(HOME)
check('back to the tall layout', until(lambda: state().get('stack') is True, 40), state()); time.sleep(4); shot('10-phone-again')


def holes(n):
    """Blocks of the menu that are pure black, so never drawn. The strip beside the camera hole is meant to be black."""
    from PIL import Image
    im = Image.open(f'results/{n}.png').convert('L')
    w_, h_ = im.size
    edge = max(state().get('inset') or [0]) * 3
    b, out = min(w_, h_) // 9, []
    for y in range(edge if h_ > w_ else 0, h_ - b, b):
        for x in range(edge if w_ > h_ else 0, w_ - b, b):
            if im.crop((x, y, x + b, y + b)).getextrema()[1] < 6:
                out.append((x, y))
    return out


def settled(n, name):
    for t in range(6):
        time.sleep(4); shot(n)
        if not holes(n):
            break
    check(name, not holes(n), f'{len(holes(n))} black blocks after {4 + 4 * t} s')


def strip(n):
    """How far down the menu starts, in pixels."""
    from PIL import Image
    im = Image.open(f'results/{n}.png').convert('L')
    x = im.size[0] // 2
    return next((y for y in range(im.size[1]) if im.getpixel((x, y)) > 120), 0)


settled('11-settled', 'it is whole after changing shape')
check('room for the camera hole is back', (state().get('inset') or [0])[0] > 30, state().get('inset'))
for i in range(3):
    sh('wm size 2400x1080'); until(lambda: state().get('stack') is False, 20)
    settled(f'12-turned-{i}', f'whole after turning sideways, {i + 1}')
    sh('wm size reset'); until(lambda: state().get('stack') is True, 20)
    settled(f'13-upright-{i}', f'whole after turning back, {i + 1}')
    check(f'the menu starts below the camera hole, {i + 1}', strip(f'13-upright-{i}') > 90, strip(f'13-upright-{i}'))
# ---- an unfolded phone, nearly square, and folded again
for i in range(2):
    sh('wm size 1726x2156'); sh('wm density 400')
    check(f'an unfolded phone gets the preview on top, {i + 1}', until(lambda: state().get('shp') == 'square' and state().get('lay') == 'top', 40), state())
    settled(f'14-unfolded-{i}', f'whole after unfolding, {i + 1}')
    check(f'icons have a good size after unfolding, {i + 1}', 3 <= state().get('rows', 0) <= 5, state())
    sh('wm size reset'); sh('wm density reset'); until(lambda: state().get('shp') == 'tall', 20)
    settled(f'15-folded-{i}', f'whole after folding, {i + 1}')
    check(f'icons have a good size after folding, {i + 1}', 5 <= state().get('rows', 0) <= 7, state())

# ---- the new layouts, on the device itself, in three shapes
def ev(js):
    import json, urllib.request, websocket
    try:
        adb('forward', 'tcp:9222', 'localabstract:webview_devtools_remote_' + sh('pidof ' + PKG).strip().split()[0])
        q = json.loads(urllib.request.urlopen('http://localhost:9222/json', timeout=20).read())[0]
        w = websocket.create_connection(q['webSocketDebuggerUrl'], suppress_origin=True, timeout=40)
        w.send(json.dumps({'id': 1, 'method': 'Runtime.evaluate', 'params': {'expression': js, 'returnByValue': True}}))
        while True:
            r = json.loads(w.recv())
            if r.get('id') == 1:
                w.close(); r = r['result']
                return 'ERR ' + str(r['exceptionDetails'].get('exception', {}).get('description')) if 'exceptionDetails' in r else r['result'].get('value')
    except Exception as e:
        return 'ERR ' + repr(e)


key(HOME); time.sleep(2)
check('the test can steer the menu', ev('dem.st().on') not in (None, 0) and 'ERR' not in str(ev('1')), str(ev('dem.st().on')))
bad0 = "dem.log.filter(l=>/could not be drawn|Error|rror:/.test(JSON.stringify(l))).length"
e0 = ev(bad0)
for name, size, dens in (('phone', None, None), ('odin', '1080x1920', '320'), ('unfolded', '1726x2156', '400')):
    if size:
        sh('wm size ' + ('1920x1080' if name == 'odin' else size)); sh('wm density ' + dens); time.sleep(8); key(HOME); time.sleep(6)
    for th, tl, bl in (('Series', 'home', 'lib'), ('Showcase', 'show', 'mosaic'), ('Lineup', 'show', 'row'), ('Gallery', 'case', 'flow'), ('Records', None, 'flow'), ('Cinema', None, 'flow'), ('Cases', None, 'flow'), ('OLED', None, None)):
        ev(f"dem.set.close();dem.theme('{th}');dem.pick(1,1,true);1"); time.sleep(5); shot(f'30-{name}-{th.lower()}')
        if th not in ('OLED',):
            fl = ev("(()=>{const d=document.getElementById('dev').className.split(' '),T=dem.B().T;return [d.includes('flow'),!d.includes('flowa')||!!T.jart].join()})()")
            check(f'{name}: {th} flows together', fl == 'true,true', fl)
        if bl in ('lib', 'mosaic', 'row'):
            big = ev("(()=>{const T=dem.B().T;return Object.keys(T).filter(k=>/^[bc]:/.test(k)&&T[k]).length})()")
            check(f'{name}: {th} has its large pictures', isinstance(big, int) and big > 0, big)
        got = ev("[dem.s.t,dem.s.tl,dem.s.bl].join()")
        check(f'{name}: {th}', str(got).split(',')[0] == th and (not tl or str(got).split(',')[1] == tl) and (not bl or str(got).split(',')[2] == bl), got)
    ev("dem.theme('White');dem.put('tl','disc');dem.put('dk',true);1"); time.sleep(5); shot(f'31-{name}-disc-dock')
    ev("dem.put('tl','clock');dem.put('ck','melt');1"); time.sleep(5); shot(f'32-{name}-clock')
    ev("dem.put('tl','classic');dem.put('bl','grid');dem.put('dk',false);dem.set.open('lay');1"); time.sleep(4); shot(f'33-{name}-settings'); ev('dem.set.close();1')
check('no errors while drawing any of it', ev(bad0) == e0, f'{e0} then {ev(bad0)} ' + str(ev("JSON.stringify(dem.log.slice(0,6))"))[:600])
sh('wm size reset'); sh('wm density reset'); time.sleep(5)
print('\n'.join(log().splitlines()[-25:])[:3500])

# ---- the sleek look, and live wallpapers, driven through the page itself
import urllib.request
import websocket


def ev(js):
    try:
        adb('forward', 'tcp:9222', 'localabstract:webview_devtools_remote_' + sh('pidof ' + PKG).strip().split()[0])
        q = json.loads(urllib.request.urlopen('http://localhost:9222/json', timeout=20).read())[0]
        c = websocket.create_connection(q['webSocketDebuggerUrl'], suppress_origin=True, timeout=40)
        c.send(json.dumps({'id': 1, 'method': 'Runtime.evaluate', 'params': {'expression': js, 'returnByValue': True}}))
        while True:
            r = json.loads(c.recv())
            if r.get('id') == 1:
                c.close(); r = r['result']
                return 'ERR ' + str(r['exceptionDetails'].get('exception', {}).get('description')) if 'exceptionDetails' in r else r['result'].get('value')
    except Exception as e:
        return 'ERR ' + repr(e)


def style(t):
    ev("dem.set.open('look'),1"); time.sleep(1); ev(f"document.querySelector('[data-t={t}]').click()"); time.sleep(1.5)
    ev("document.getElementById('tryk').click()"); time.sleep(1); ev('dem.set.close(),1'); time.sleep(3)          # a style is only tried until Keep
    if ev('dem.s.t') != t:
        check(f'{t} was kept', False, ev('dem.s.t'))


odd = []
for k in ('home', 'layout', 'look', 'color', 'wall', 'bars', 'icons', 'widgets', 'text', 'screens', 'fix', 'save', 'about'):
    ev(f"dem.set.open('{k}'),1"); time.sleep(.6); x = str(ev('document.body.innerText')); odd += [k + ': ' + w for w in ('undefined', 'NaN', '[object') if w in x]
    if k in ('home', 'bars'):
        shot('25-' + k)
check('no settings page shows a broken word', not odd, odd)
ev("dem.set.open('bars'),1"); time.sleep(3); shot('27-preview')
x = ev("(()=>{const q=i=>document.querySelector(i).getBoundingClientRect(),a=q('#top'),b=q('#pvb'),c=q('#tin'),t=q('#tip');return JSON.stringify([c.width<a.width*.7,b.right<=a.right+1&&b.bottom<=a.bottom+1,!!document.querySelector('#pvc #gear'),t.right<=c.left+1||t.top>=c.bottom-1])})()")
check('settings shows the whole screen, small', x == '[true,true,true,true]', x)
ev("dem.set.fo(dem.set.rk().findIndex(r=>r[2]=='The preview shows')),dem.press('left'),1"); time.sleep(2); ev('dem.set.close(),1'); time.sleep(2); shot('28-only-wallpaper')
check('only the wallpaper up there', ev("[...document.querySelectorAll('#stat *,#label *,.hint')].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility!='hidden').length") == 0)
ev("dem.set.open('bars'),1"); time.sleep(1); ev("dem.set.fo(dem.set.rk().findIndex(r=>r[2]=='The preview shows')),dem.press('right'),1"); time.sleep(1)
ev('dem.set.close(),1'); key(HOME); time.sleep(1)
n = ev('dem.slots.filter(Boolean).length'); ev('dem.MS.start(),1'); time.sleep(1.5)
ev("[0,1,2].forEach(i=>document.querySelectorAll('#cells .cell')[dem.slots.map((t,j)=>t?j:-1).filter(j=>j>=0)[i]].click())"); time.sleep(1); shot('26-several')
ev("document.querySelector('#msb [data-k=off]').click()"); time.sleep(1.5)
check('three picked together leave home together', ev('dem.slots.filter(Boolean).length') == n - 3, f"{n} -> {ev('dem.slots.filter(Boolean).length')}")
ev('dem.set.undo(),1'); time.sleep(1); check('and undo brings them back', ev('dem.slots.filter(Boolean).length') == n)
ev("dem.put('opl','max');dem.optimize(true);1"); time.sleep(3); check('Fastest turns on', ev('dem.lean') == 2, ev('dem.lean')); ev("dem.optimize(false);dem.put('opl','key');1"); time.sleep(2)
ev("dem.AL.open(undefined,true);1"); time.sleep(3); ev("['c','h','r'].forEach(k=>dem.AL.type(k));1"); time.sleep(2); shot('34-search'); check('the search finds Chrome', ev('dem.AL.st().first') == 'Chrome', ev('JSON.stringify(dem.AL.st())')); ev('dem.AL.close();1'); time.sleep(2)
ev("dem.theme('White');dem.put('dk',true);dem.put('dkb','slant');1"); time.sleep(5); n_ = ev("document.querySelectorAll('#dock:not([hidden]) button').length"); shot('35-dock'); check('the dock holds seven apps', n_ == 7, n_); ev("dem.put('dk',false);1"); time.sleep(2)
ev('dem.boot();1'); time.sleep(1); shot('36-start'); time.sleep(8); check('the start ends by itself, with its sound', ev("document.getElementById('bootb').hidden") is True and 'dem' in str(ev('JSON.stringify(dem.bt.heard)')), ev('JSON.stringify([dem.bt.heard,dem.s.bsnd])'))
sh('am start -a android.settings.SETTINGS'); time.sleep(3); key(HOME); time.sleep(2); style('Sleek'); shot('21-sleek')
n = ev('dem.LV.n'); time.sleep(4); n2 = ev('dem.LV.n')
check('Sleek: the wallpaper moves', isinstance(n2, int) and n2 - n > 6, f'{n} to {n2} in 4 s')
for m in ('grid', 'aurora', 'sea'):
    ev(f"dem.put('lv','{m}'),1"); time.sleep(2.5); shot('22-' + m)
adb('push', 'test/clip.mp4', '/sdcard/Movies/clip.mp4'); sh('content call --uri content://media --method scan_volume --arg external_primary')
ev("dem.set.open('wall'),1"); time.sleep(1.5)
ev("[...document.querySelectorAll('#set button')].find(b=>b.textContent.includes('Your own video')).click()"); time.sleep(5)
x = ''
for q in range(6):
    sh('uiautomator dump /sdcard/u.xml'); x = sh('cat /sdcard/u.xml')
    box = r'[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"'
    m = re.search(r'text="clip.mp4"' + box, x)
    v = m or (q % 2 and re.search(r'text="(?:Videos|Movies)"' + box, x)) or re.search(r'content-desc="Show roots"' + box, x)
    if v:
        v = [int(i) for i in v.groups()]; sh(f'input tap {(v[0] + v[2]) // 2} {(v[1] + v[3]) // 2 - (40 if m else 0)}')
    time.sleep(3)
    if m:
        break
else:
    print('   the picker shows', re.findall(r'text="([^"]+)"', x)[:40]); shot('picker')
check('your own video is copied in', until(lambda: str(ev('dem.s.v1')).endswith('.mp4'), 15), ev('dem.s.v1'))
check('and it plays', until(lambda: ev('!!(dem.LV.VD.w1&&dem.LV.VD.w1.ok&&dem.LV.VD.w2&&dem.LV.VD.w2.ok)') is True, 20), ev('JSON.stringify([dem.LV.VD.w1&&dem.LV.VD.w1.ok,dem.LV.VD.w1&&dem.LV.VD.w1.bad])'))
ev('dem.set.close(),1'); key(HOME); time.sleep(3); shot('23-video')
ev("dem.s.v1=dem.s.v2=null;dem.put('lv',''),1"); style('White'); check('back to White, with its own bars', ev('dem.s.t+dem.s.lv+dem.s.tbg+dem.s.big') == 'Whitetruetrue', ev('dem.s.t+dem.s.lv+dem.s.tbg+dem.s.big')); shot('24-white-again')
style('Sleek')

sh(f'monkey -p {PKG} --pct-syskeys 0 --throttle 30 -s 7 1500', t=200); key(HOME); time.sleep(3)
print('device answers:', repr(sh('echo yes').strip()), sh('cat /proc/loadavg').strip(), sh('dumpsys meminfo ' + PKG + ' | grep "TOTAL PSS"').strip())
crash = sh('logcat -d -b crash | grep -A12 ' + PKG)
check('no crash in 1,500 random events', not crash.strip(), crash[:900])
if not until(lambda: PKG in front(), 12):          # an app the random taps had opened came up late
    print('late:', front()); key(HOME)
check('still there after that', until(lambda: PKG in front(), 25), front())
# Chromium's own note about a video picture that was already gone. The next one, a moment later, is drawn
e = [l for l in log().splitlines() if re.search(r'Error|Uncaught|ERROR|said no', l) and not re.search(r'mailbox|shared image|CopyTexture', l)]
check('no script errors', not e, e[:5])
print(f'{sum(results)} of {len(results)}')
raise SystemExit(0 if all(results) else 1)
