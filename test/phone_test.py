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
key(HOME)
check('it becomes the home app', until(lambda: PKG in front(), 40), front())
check('the menu starts', until(lambda: 'one: ready' in log(), 90))
until(lambda: state().get('shape'), 40); calm(); time.sleep(4)
s = state()
check('an upright phone gets the tall layout', s.get('tall') and s.get('stack'), s)
check('touch mode, because there is no controller', s.get('touch'), s)
shot('01-phone')
w, h = map(int, re.findall(r'(\d+)x(\d+)', sh('wm size'))[-1])
row = h * .515                                   # the first line of icons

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
check('swipe up opens search', until(lambda: state().get('sheet'), 10), state())
time.sleep(1.2); shot('04-search')
key(BACK)
check('Back closes it', until(lambda: not state().get('sheet'), 10), state())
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


def dark(n):
    """How much of the icon half is pure black, so not drawn."""
    from PIL import Image
    im = Image.open(f'results/{n}.png').convert('L')
    w_, h_ = im.size
    px = im.crop((0, int(h_ * .42), w_, int(h_ * .9))).resize((60, 60)).tobytes()
    return sum(v < 6 for v in px) / len(px)


for i in range(8):
    time.sleep(4); shot('11-settled')
    if dark('11-settled') < .3 and (state().get('inset') or [0])[0] > 10:
        break
check('it settles after changing shape', dark('11-settled') < .3, f'{dark("11-settled"):.2f} dark after {4 + 4 * i} s')
check('room for the camera hole is back', (state().get('inset') or [0])[0] > 10, state().get('inset'))
print('\n'.join(log().splitlines()[-25:])[:3500])

sh(f'monkey -p {PKG} --pct-syskeys 0 --throttle 30 -s 7 1500', t=200); key(HOME); time.sleep(3)
print('device answers:', repr(sh('echo yes').strip()), sh('cat /proc/loadavg').strip(), sh('dumpsys meminfo ' + PKG + ' | grep "TOTAL PSS"').strip())
crash = sh('logcat -d -b crash | grep -A12 ' + PKG)
check('no crash in 1,500 random events', not crash.strip(), crash[:900])
check('still there after that', until(lambda: PKG in front(), 25), front())
e = [l for l in log().splitlines() if re.search(r'Error|Uncaught|ERROR|said no', l)]
check('no script errors', not e, e[:5])
print(f'{sum(results)} of {len(results)}')
raise SystemExit(0 if all(results) else 1)
