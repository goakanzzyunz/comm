"""인기글 수집 실행 파일.

사용법:
    python collector/collect.py              # GitHub 서버용 (cloud 사이트만)
    python collector/collect.py --where local  # 내 PC용 (에펨·더쿠·뽐뿌)
    python collector/collect.py --where all
    python collector/collect.py --only clien dcbest

사이트마다 docs/data/<키>.json 파일 하나에 결과를 저장한다.
파일이 사이트별로 나뉘어 있어서 GitHub과 내 PC가 동시에 올려도 충돌하지 않는다.
수집에 실패하면 이전 목록을 그대로 두고 오류만 기록한다.
"""
import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent))
from sources import SOURCES  # noqa: E402

DATA_DIR = Path(__file__).resolve().parent.parent / "docs" / "data"
KEEP_SEEN = 3 * 24 * 3600  # 처음 본 시각 기록은 3일만 보관

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.5",
}


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def fetch_browser(url):
    """보안 검사에 막혔을 때 쓰는 예비 수단: 진짜 브라우저(Playwright)로 연다.
    pip install playwright && playwright install chromium 이 되어 있을 때만 동작."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(user_agent=HEADERS["User-Agent"], locale="ko-KR")
        page.goto(url, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(4000)  # 보안 검사 통과 대기
        html = page.content()
        b.close()
    return html


def fetch(url, allow_browser=False):
    try:
        r = requests.get(url, headers=HEADERS, timeout=20)
        r.raise_for_status()
        # 인코딩은 BeautifulSoup이 meta charset을 보고 판단하도록 bytes를 넘긴다
        return r.content
    except Exception:
        if not allow_browser:
            raise
        try:
            return fetch_browser(url)
        except ImportError:
            raise RuntimeError("일반 접속이 막힘. Playwright 설치 시 브라우저 방식으로 재시도 가능")


def collect_one(key, src):
    path = DATA_DIR / f"{key}.json"
    prev = load(path)
    seen = prev.get("seen", {})  # url -> 처음 본 시각(epoch)
    now = int(time.time())
    result = {"key": key, "name": src["name"], "source": src["url"]}
    try:
        local = src["where"] == "local"
        html = fetch(src["url"], allow_browser=local)
        items = src["parse"](html)
        if not items and local and isinstance(html, bytes):  # 200인데 보안검사 페이지가 온 경우
            try:
                items = src["parse"](fetch_browser(src["url"]))
            except ImportError:
                pass
        if not items:
            raise RuntimeError("목록이 비어 있음 (사이트 구조가 바뀌었을 수 있음)")
        for rank, it in enumerate(items, 1):
            it["rank"] = rank
            it["first_seen"] = seen.get(it["url"], now)
            seen[it["url"]] = it["first_seen"]
        result.update(ok=True, error=None, updated=now_iso(), items=items)
        print(f"[OK]   {src['name']}: {len(items)}개")
    except Exception as e:  # 실패해도 이전 목록 유지
        result.update(ok=False, error=str(e)[:200],
                      updated=prev.get("updated"), items=prev.get("items", []))
        print(f"[FAIL] {src['name']}: {e}")
    result["checked"] = now_iso()
    result["seen"] = {u: t for u, t in seen.items() if now - t < KEEP_SEEN}
    path.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    return result["ok"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--where", choices=["cloud", "local", "all"], default="cloud")
    ap.add_argument("--only", nargs="*", help="특정 사이트 키만 수집")
    args = ap.parse_args()

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    keys = args.only or [k for k, s in SOURCES.items()
                         if args.where == "all" or s["where"] == args.where]
    ok = 0
    for i, key in enumerate(keys):
        if i:
            time.sleep(1.5)  # 사이트에 부담 주지 않게 간격 두기
        ok += collect_one(key, SOURCES[key])
    print(f"완료: {ok}/{len(keys)} 성공")


if __name__ == "__main__":
    main()
