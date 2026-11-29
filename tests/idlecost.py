# v54.36: two things that kept the browser busy while nothing was happening.
#  1) the title card never let the game sleep (its ready-screen ad, never on screen there, counted as "busy"): ~80% of a core
#  2) the result overlay's live backdrop-filter re-blurred the whole screen on every compositor frame: ~90% of a core
# Now the title sleeps, and the result shows a soft still (#resultBg) taken once.
import asyncio, sys
from playwright.async_api import async_playwright
from _env import ROOT_URL, CHROME
F = sys.argv[1] if len(sys.argv) > 1 else 'pitcher.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':1280,'height':800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(ROOT_URL + F); await pg.wait_for_timeout(3000)
        await pg.evaluate("window.__d = 0; const o = draw; window.draw = function(){ __d++; return o(); }; 0")
        await pg.wait_for_timeout(1500)
        intro_draws = await pg.evaluate("__d")
        await pg.click('#startBtn'); await pg.wait_for_timeout(600)
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(400)
        await pg.evaluate("startDemo(DEMO_H); wake(); 0")
        await pg.wait_for_function("state === 'result'", timeout=40000, polling=100)
        await pg.wait_for_timeout(500)
        bf = await pg.evaluate("getComputedStyle(document.getElementById('result')).backdropFilter")
        bg = await pg.evaluate("""(() => { const c = document.getElementById('resultBg'); const r = c.getBoundingClientRect();
            const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let lit = 0; for (let i = 0; i < d.length; i += 4) if (d[i+3] > 0 && d[i] + d[i+1] + d[i+2] > 30) lit++;
            return [getComputedStyle(c).display, Math.round(r.width), Math.round(r.height), c.width, lit/(d.length/4)]; })()""")
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(300)
        gone = await pg.evaluate("getComputedStyle(document.getElementById('resultBg')).display")
        print('title draws in 1.5s', intro_draws, '| result backdrop-filter', bf, '| still', bg, '| after reset', gone, '| errors', errs)
        ok = intro_draws <= 3 and bf in ('none', '') and bg[0] == 'block' and bg[1] == 1280 and bg[2] == 800 and bg[4] > 0.9 and gone == 'none' and not errs
        print('RESULT', 'PASS' if ok else 'FAIL'); await b.close()
asyncio.run(main())
