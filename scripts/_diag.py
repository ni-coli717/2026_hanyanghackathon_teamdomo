from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=swiftshader"]);g=b.new_page(viewport={"width":1366,"height":768})
    g.goto("https://odor-compass.streamlit.app/?demo=1");g.wait_for_timeout(35000)
    f=next(x for x in g.frames if "demo_web" in x.url)
    f.locator("body").click(position={"x":700,"y":20})
    for k in "123456":
        g.keyboard.press(k);g.wait_for_timeout(9000);g.screenshot(path=f"shots/k{k}.png")
    g.goto("https://odor-compass.streamlit.app/");g.wait_for_timeout(30000);g.screenshot(path="shots/live.png")
