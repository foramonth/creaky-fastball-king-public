# v54.44: Esc goes back to the title screen (it used to be a second 다시). Space still restarts the pitch.
# v54.45: the ⌂ 처음 화면 button does the same as Esc.
import asyncio, sys
from playwright.async_api import async_playwright
from _env import ROOT_URL, CHROME
F = sys.argv[1] if len(sys.argv) > 1 else 'pitcher_release.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':1280,'height':800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(ROOT_URL + F); await pg.wait_for_timeout(400)
        await pg.click('#startBtn'); await pg.wait_for_timeout(400)
        st = lambda: pg.evaluate("[state, !document.getElementById('intro').classList.contains('hidden'), !document.getElementById('result').classList.contains('hidden')]")
        await pg.keyboard.down('KeyK'); await pg.keyboard.down('KeyL'); await pg.keyboard.down('KeyQ'); await pg.wait_for_timeout(300)
        a = await st()                                                # mid windup
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(200)
        b1 = await st()                                               # Space: back on the mound, ready
        await pg.keyboard.up('KeyQ'); await pg.keyboard.up('KeyK'); await pg.keyboard.up('KeyL')
        await pg.keyboard.down('KeyK'); await pg.keyboard.down('KeyL'); await pg.wait_for_timeout(200)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(300)
        c = await st()                                                # Esc: the title card
        await pg.keyboard.up('KeyK'); await pg.keyboard.up('KeyL')
        held = await pg.evaluate("Object.values(down).some(Boolean)")
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(300)
        d = await st()                                                # Space on the title: start again
        await pg.click('#homeBtn'); await pg.wait_for_timeout(300)
        e = await st()                                                # the button: the title card too
        print('button', e, '| windup', a, '| after Space', b1, '| after Esc', c, 'keys still held', held, '| Space on title', d, '| errors', errs)
        ok = a[0] == 'windup' and b1[0] == 'ready' and c == ['intro', True, False] and not held and d[0] == 'ready' and not d[1] and e == ['intro', True, False] and not errs
        print('RESULT', 'PASS' if ok else 'FAIL'); await b.close()
asyncio.run(main())
