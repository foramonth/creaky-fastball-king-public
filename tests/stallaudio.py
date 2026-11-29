# v54.32: the sound went silent mid-flight and stayed off until the next key press (user video: 16s of digital silence
# during a reverse mega, back the moment a key started the next pitch). The audio context was left suspended while
# the game kept drawing. Now the frame loop brings a suspended context back by itself, and a short frame hitch
# (under 2s) no longer parks the sound at all.
import asyncio, sys
from playwright.async_api import async_playwright
from _env import ROOT_URL, CHROME
F = sys.argv[1] if len(sys.argv) > 1 else 'pitcher.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: print(m.text) if m.text.startswith('SUS') else None)
        await pg.goto(ROOT_URL + F); await pg.wait_for_timeout(400)
        await pg.click('#startBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("startDemo(DEMO_R)"); await pg.wait_for_timeout(3000)        # reverse mega, in flight
        st = await pg.evaluate("state")
        # 1) the context gets suspended behind the game's back (no key presses afterwards)
        await pg.evaluate("AC.suspend()"); await pg.wait_for_timeout(1500)
        healed = await pg.evaluate("AC.state")
        # 2) frames held back for 1.2s while timers run (the watchdog used to park the sound at 0.7s)
        await pg.evaluate("""window.__sus = 0; const s0 = AC.suspend.bind(AC); AC.suspend = () => { __sus++; console.log('SUS ' + new Error().stack.split(String.fromCharCode(10)).slice(1,4).join(' / ') + ' gap ' + (performance.now() - lastFrameAt)); return s0(); }; 0""")
        await pg.evaluate("window.__raf = requestAnimationFrame; window.requestAnimationFrame = f => setTimeout(() => __raf(f), 1200); 0")
        await pg.wait_for_timeout(1500)
        await pg.evaluate("window.requestAnimationFrame = __raf; 0"); await pg.wait_for_timeout(1000)
        parked = await pg.evaluate("__sus"); after = await pg.evaluate("AC.state")
        # 3) M still mutes (gain), and the self-heal doesn't fight it
        await pg.keyboard.press('KeyM'); await pg.wait_for_timeout(800)
        mute = await pg.evaluate("[muted, OUT.gain.value]"); await pg.keyboard.press('KeyM')
        print('state', st, 'healed', healed, 'suspends during hitch', parked, 'after hitch', after, 'mute', mute, 'errors', errs)
        ok = st == 'flight' and healed == 'running' and parked == 0 and after == 'running' and mute[0] and mute[1] == 0
        print('RESULT', 'PASS' if ok and not errs else 'FAIL'); await b.close()
asyncio.run(main())
