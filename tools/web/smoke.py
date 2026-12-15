import asyncio, sys, os
from playwright.async_api import async_playwright
async def main():
    os.makedirs('shots', exist_ok=True)
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
        await pg.goto('http://localhost:8765/');await pg.wait_for_timeout(1500)
        await pg.screenshot(path='shots/w1.png')
        await pg.click('.srow[data-s="2"]');await pg.wait_for_timeout(1500)
        await pg.evaluate("document.getElementById('a255').scrollIntoView({block:'start'});window.scrollBy(0,-120)");await pg.wait_for_timeout(500)
        await pg.screenshot(path='shots/w2.png')
        await pg.click('#a255 .ar >> nth=0');await pg.wait_for_timeout(800)
        await pg.screenshot(path='shots/w3.png')
        await pg.evaluate("document.querySelectorAll('#chips .chip')[1]?.click()");await pg.wait_for_timeout(500)
        await pg.screenshot(path='shots/w4.png')
        print(errs)
        if errs: sys.exit('JS errors: '+repr(errs))
        await b.close()
asyncio.run(main())
