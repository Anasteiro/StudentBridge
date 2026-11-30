import asyncio, json, sys, base64
from playwright.async_api import async_playwright
CASES={"front":([-0.3,0.3,0.5],[-0.5,-0.3,0.2]),"behind":([-0.3,0.3,-0.4],[-0.5,-0.3,-0.4]),"flat":([-0.2,0.4,0.0],None)}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader","--enable-unsafe-swiftshader"])
        for url in sys.argv[1:]:
            for name,(t,e) in CASES.items():
                pg = await b.new_page(); pg.on("pageerror", lambda e: print("E:", str(e)[:300]))
                await pg.goto("http://127.0.0.1:8031/rig2.html"); await pg.wait_for_timeout(300)
                r = await pg.evaluate("([u,t,e])=>window.runBack(u,t,e)",[url,t,e])
                png=r.pop("png"); open(f"/tmp/armt/b_{name}_{url.strip('/').split('.')[0]}.png","wb").write(base64.b64decode(png.split(",")[1]))
                print(url,name,json.dumps(r)); await pg.close()
        await b.close()
asyncio.run(main())
