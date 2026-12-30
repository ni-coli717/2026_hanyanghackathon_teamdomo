"""배포된 코넥트를 실제 브라우저로 열어 잠들지 않게 하고, 화면이 뜨는지 확인한다.

Streamlit Community Cloud 는 12시간쯤 접속이 없으면 앱을 재운다. 단순 HTTP 요청은 접속으로 치지 않아 브라우저로 연다.
  python -m scripts.keep_awake            # GitHub Actions(.github/workflows/keep_awake.yml)
  python -m scripts.keep_awake --trace    # 통신 기록까지 출력(원인 확인용)
"""
from __future__ import annotations

import sys
import time

from playwright.sync_api import sync_playwright

URL = "https://odor-compass.streamlit.app/?demo=1"
WAKE_BUTTON = "Yes, get this app back up!"
LIMIT_S = 300                      # 깨어나는 데 몇 분 걸릴 수 있다


def app_ready(page) -> bool:
    return any("demo_web" in f.url for f in page.frames)


def main() -> int:
    trace = "--trace" in sys.argv
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1366, "height": 768})
        if trace:
            page.on("console", lambda m: print("console", m.type, m.text[:300]))
            page.on("response", lambda r: print("http", r.status, r.url[:160]) if r.status >= 400 else None)

            def on_ws(ws):
                print("ws open", ws.url[:160])
                ws.on("framereceived", lambda d: print("ws <-", len(d), str(d[:200])[:260]))
                ws.on("framesent", lambda d: print("ws ->", len(d)))
                ws.on("close", lambda *_: print("ws close"))
                ws.on("socketerror", lambda e: print("ws error", e))
            page.on("websocket", on_ws)
        page.goto(URL, wait_until="domcontentloaded")
        start = time.time()
        limit = 90 if trace else LIMIT_S
        while time.time() - start < limit:
            if app_ready(page):
                page.wait_for_timeout(5000)
                print(f"화면 확인 · {time.time() - start:.0f}초")
                browser.close()
                return 0
            button = page.get_by_role("button", name=WAKE_BUTTON)
            if button.count():
                print("잠들어 있어 깨움")
                button.first.click()
            page.wait_for_timeout(3000)
        print("화면이 뜨지 않음")
        page.screenshot(path="keep_awake.png")
        browser.close()
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
