# v54.33: the 응원단 chant was built live, all at once: ~3,400 audio nodes (272 voices with 3 filters each) in one frame,
# ~50% of a CPU core for the audio thread on its own. On the result screen, on top of the band, that overloaded the audio
# and every sound dropped out (user video). The chant is now baked once and played as one buffer.
# v54.34: the band's crowd shouts and claps too (they were about half of the music's audio work).
import asyncio, sys
from playwright.async_api import async_playwright
from _env import ROOT_URL, CHROME
F = sys.argv[1] if len(sys.argv) > 1 else 'pitcher_release.html'
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox', '--autoplay-policy=no-user-gesture-required'])
        pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(ROOT_URL + F); await pg.wait_for_timeout(400)
        await pg.click('#startBtn'); 
        baked = 0
        for _ in range(60):                                                   # the bake starts ~2.6s after the audio and takes a few seconds
            await pg.wait_for_timeout(500)
            baked = await pg.evaluate("typeof CHANT.bufs === 'object' && !!CHANT.bufs[138] && CHANT.bufs[138].length")
            if baked: break
        await pg.evaluate("""window.__n = 0; for (const k of ['createOscillator','createGain','createBiquadFilter','createBufferSource','createStereoPanner']){
            const o = AC[k].bind(AC); AC[k] = (...a) => { __n++; return o(...a); }; } 0""")
        # count inside one synchronous call: between separate evaluate() calls the band's scheduler adds its own nodes
        n = await pg.evaluate("(() => { ORG.bpm = 138; __n = 0; crowdChant(); return __n; })()")
        # the baked chant must carry sound (not an empty buffer)
        peak = await pg.evaluate("(() => { const b = CHANT.bufs && CHANT.bufs[138] && CHANT.bufs[138][0]; if (!b) return 0; let m = 0; const d = b.getChannelData(0); for (let i = 0; i < d.length; i += 7) m = Math.max(m, Math.abs(d[i])); return m; })()")
        for _ in range(20):
            if await pg.evaluate("typeof MUSIC_BAKE === 'object' && ['clap', shoutKey('e', 0.3, 1.25), shoutKey('i', 60/138*0.6, 1.15), shoutKey('eo', 60/138*0.8, 1.0)].every(k => MUSIC_BAKE.bufs[k])"): break
            await pg.wait_for_timeout(500)
        mn = await pg.evaluate("(() => { __n = 0; crowdShout(AC.currentTime + 0.3, 'i', 60/138*0.6, 1.15, 0.018); crowdClap(AC.currentTime + 0.3, 0.15); return __n; })()")
        print('baked takes', baked, 'nodes per chant', n, 'peak', round(peak, 3), 'nodes per band shout+clap', mn, 'errors', errs)
        ok = baked == 2 and n <= 10 and peak > 0.05 and mn <= 6 and not errs
        print('RESULT', 'PASS' if ok else 'FAIL'); await b.close()
asyncio.run(main())
