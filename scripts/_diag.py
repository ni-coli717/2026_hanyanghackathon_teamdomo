from playwright.sync_api import sync_playwright
B="https://odor-compass.streamlit.app/"
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader"])
    for n,u in [("demo","?demo=1"),("main",""),("wx","?diag=wx")]:
        g=b.new_page(viewport={"width":1366,"height":768});g.goto(B+u);g.wait_for_timeout(35000);g.screenshot(path=f"{n}.png")
        for f in g.frames:
            try:t=f.locator("body").inner_text(timeout=3000)
            except Exception:continue
            if t.strip() and "status" not in f.url: print("==",n,f.url[:80]);print(t[:900])
