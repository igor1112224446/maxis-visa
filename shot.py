import sys
from playwright.sync_api import sync_playwright
pages=sys.argv[1:]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for name in pages:
        for w,tag in [(1366,"d"),(390,"m")]:
            pg=b.new_page(viewport={"width":w,"height":900})
            errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)))
            pg.goto(f"file:///home/claude/maxis-visa/site/{name}"); pg.wait_for_timeout(400)
            pg.screenshot(path=f"/tmp/{name}-{tag}.png",full_page=True)
            if errs: print(name,errs)
    b.close()
