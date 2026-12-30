"""배포된 코넥트의 본웹과 시연웹을 실제 브라우저로 열어 잠들지 않게 하고, 화면이 뜨는지 확인한다.

Streamlit Community Cloud 는 12시간쯤 접속이 없으면 앱을 재운다. 단순 HTTP 요청은 접속으로 치지 않아 브라우저로 연다.
  python -m scripts.keep_awake            # GitHub Actions(.github/workflows/keep_awake.yml)
  python -m scripts.keep_awake --trace    # 통신 기록까지 출력(원인 확인용)
"""
from __future__ import annotations

import sys
import time

from playwright.sync_api import Error, sync_playwright

# (이름, 주소, 화면이 떴을 때 생기는 컴포넌트 프레임). 하나라도 안 뜨면 실패로 끝낸다.
SITES = [
    ("본웹", "https://odor-compass.streamlit.app/", "odor_map"),
    ("시연웹", "https://odor-compass.streamlit.app/?demo=1", "demo_web"),
]
WAKE_BUTTON = "Yes, get this app back up!"
LIMIT_S = 300                      # 깨어나는 데 몇 분 걸릴 수 있다


def app_ready(page, component: str) -> bool:
    """컴포넌트 프레임이 있고 그 안에 글자가 그려졌는지 본다(빈 틀은 정상으로 치지 않는다)."""
    for f in page.frames:
        if component in f.url:
            try:
                if f.evaluate("document.body ? document.body.innerText.trim().length : 0") > 0:
                    return True
            except Error:              # 다시 그려지는 중이면 다음 차례에 본다
                pass
    return False


def add_trace(page) -> None:
    page.on("console", lambda m: print("console", m.type, m.text[:300]))
    page.on("response", lambda r: print("http", r.status, r.url[:160]) if r.status >= 400 else None)

    def on_ws(ws):
        print("ws open", ws.url[:160])
        ws.on("framereceived", lambda d: print("ws <-", len(d), str(d[:200])[:260]))
        ws.on("framesent", lambda d: print("ws ->", len(d)))
        ws.on("close", lambda *_: print("ws close"))
        ws.on("socketerror", lambda e: print("ws error", e))
    page.on("websocket", on_ws)


def check(browser, name: str, url: str, component: str, trace: bool) -> bool:
    page = browser.new_page(viewport={"width": 1366, "height": 768})
    if trace:
        add_trace(page)
    try:
        start = time.time()
        page.goto(url, wait_until="domcontentloaded")
        limit = 90 if trace else LIMIT_S
        while time.time() - start < limit:
            if app_ready(page, component):
                page.wait_for_timeout(5000)
                print(f"{name} 화면 확인 · {time.time() - start:.0f}초")
                return True
            button = page.get_by_role("button", name=WAKE_BUTTON)
            if button.count():
                print(f"{name} 잠들어 있어 깨움")
                button.first.click()
            page.wait_for_timeout(3000)
        failed = any(f.get_by_text("서버 연결 실패").count() for f in page.frames)
        print(f"{name} 화면이 뜨지 않음" + (" · 서버 연결 실패 안내가 보임" if failed else ""))
        page.screenshot(path=f"keep_awake_{component}.png")
    except Error as e:
        print(f"{name} 여는 중 오류 · {str(e).splitlines()[0][:200]}")
    finally:
        page.close()
    return False


def main() -> int:
    trace = "--trace" in sys.argv
    with sync_playwright() as p:
        browser = p.chromium.launch()
        results = [check(browser, *site, trace) for site in SITES]
        browser.close()
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
