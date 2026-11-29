# v54.41: a pitcher carried back over the outfield wall (reverse mega) gets a home-run call like the catcher does:
# "투수 홈런!" / "투수 장외 홈런!!" as he clears the back wall, a matching caster line, and the result title by distance.
# The tier-3 launch banner is "완벽한 이륙".
# v54.42: the dry follow-up line ("…seen outside X") must come after he lands, not 4.2s after the call while still in the air.
import asyncio, sys
from playwright.async_api import async_playwright
from _env import ROOT_URL, CHROME
F = sys.argv[1] if len(sys.argv) > 1 else 'pitcher.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':1280,'height':800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(ROOT_URL + F); await pg.wait_for_timeout(400)
        await pg.click('#startBtn'); await pg.wait_for_timeout(600)
        await pg.evaluate("""window.__msgs = []; window.__lines = []; const sm = showMsg, cm = comment;
            showMsg = function(t, ...a){ if (t) __msgs.push(t); return sm.call(this, t, ...a); };
            comment = function(t, ...a){ if (t) __lines.push(t); if (t && (t.includes('목격') || PHR.after.out.includes(t) || PHR.after.stands.includes(t))) window.__after = state; return cm.call(this, t, ...a); }; 0""")
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(400)
        await pg.evaluate("Math.random = () => 0.3; startDemo(DEMO_R); wake(); 0")   # 0.3: always the follow-up, never the pause
        await pg.wait_for_function("state === 'result'", timeout=60000, polling=100)
        after = await pg.evaluate("window.__after || null")
        msgs = await pg.evaluate("__msgs"); lines = await pg.evaluate("__lines")
        info = await pg.evaluate("[release.rmega, release.tier, Math.round(ball.x), document.getElementById('rTitle').textContent]")
        PHRS = await pg.evaluate("[...PHR.stands, ...PHR.out, ...PHR.outBig]")
        print('follow-up said while', after, '| rmega/tier/x/title', info, '| banners', msgs, '| caster', [l for l in lines if l in PHRS][:2], '| errors', errs)
        x, title = info[2], info[3]
        want = '투수 장외 홈런' if x <= -142 else '투수 홈런' if x < -104 else None
        ok = info[0] and title.startswith(want) if want else True
        ok = ok and any(m.startswith('투수') and '홈런' in m for m in msgs) and any(l in PHRS for l in lines)
        ok = ok and not any('학다리' in m for m in msgs) and (info[1] != 3 or any('완벽한 이륙' in m for m in msgs))
        ok = ok and await pg.evaluate("MEGA_MSG.r[3].includes('완벽한 이륙')") and not errs and after in ('landed', 'result')
        print('RESULT', 'PASS' if ok else 'FAIL'); await b.close()
asyncio.run(main())
