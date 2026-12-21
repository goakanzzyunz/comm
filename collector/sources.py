"""커뮤니티별 인기글 목록 파서.

각 파서는 HTML을 받아 아래 형태의 dict 목록을 돌려준다.
    {"title": 제목, "url": PC 주소, "murl": 모바일 주소(없으면 None),
     "comments": 댓글 수(int 또는 None), "cat": 말머리/게시판(없으면 None)}

본문·이미지는 가져오지 않는다. 제목과 링크만 모은다.
사이트 구조가 바뀌면 해당 파서 하나만 고치면 된다.
"""
import re
from urllib.parse import urljoin, urlparse, parse_qs

from bs4 import BeautifulSoup


def _soup(html):
    return BeautifulSoup(html, "html.parser")


def _int(text):
    if text is None:
        return None
    m = re.search(r"\d[\d,]*", text)
    return int(m.group().replace(",", "")) if m else None


def _clean(text):
    return re.sub(r"\s+", " ", text or "").strip()


# ---------------------------------------------------------------- 루리웹
def ruliweb(html):
    base = "https://bbs.ruliweb.com"
    out = []
    for tr in _soup(html).select("tr.table_body"):
        a = tr.select_one("a.subject_link")
        if not a or "/best/board/" not in a.get("href", ""):
            continue  # 핫딜·광고 줄 제외
        reply = a.select_one(".num_reply")
        strong = a.select_one(".text_over")
        if strong:
            title = _clean(strong.get_text(" "))
        else:
            title = re.sub(r"^\d+\s+", "", _clean(a.get_text(" ")))
            title = re.sub(r"\s*\(\d+\)\s*$", "", title)
        comments = _int(reply.get_text() if reply else None)
        url = urljoin(base, a["href"]).split("?")[0]
        out.append({"title": title, "url": url,
                    "murl": url.replace("bbs.ruliweb.com", "m.ruliweb.com"),
                    "comments": comments, "cat": None})
    return out


# ---------------------------------------------------------------- 보배드림
def bobae(html):
    out = []
    for a in _soup(html).select("a.bsubject"):
        tr = a.find_parent("tr")
        href = a.get("href", "")
        no = parse_qs(urlparse(href).query).get("No", [None])[0]
        cat = tr.select_one("td.category") if tr else None
        reply = tr.select_one(".totreply") if tr else None
        out.append({
            "title": _clean(a.get("title") or a.get_text()),
            "url": f"https://www.bobaedream.co.kr/view?code=best&No={no}",
            "murl": f"https://m.bobaedream.co.kr/board/bbs_view/best/{no}" if no else None,
            "comments": _int(reply.get_text() if reply else None),
            "cat": _clean(cat.get_text()) if cat else None,
        })
    return out


# ---------------------------------------------------------------- 클리앙
def clien(html):
    out = []
    for it in _soup(html).select("div.list_item.symph_row"):
        a = it.select_one("a.list_subject")
        if not a:
            continue
        title_el = a.select_one(".subject_fixed") or a
        url = urljoin("https://www.clien.net", a["href"]).split("?")[0]
        reply = it.select_one(".rSymph05")
        cat = it.select_one(".shortname")
        out.append({"title": _clean(title_el.get("title") or title_el.get_text()),
                    "url": url, "murl": None,
                    "comments": _int(reply.get_text() if reply else None),
                    "cat": _clean(cat.get_text()) if cat else None})
    return out


# ---------------------------------------------------------------- 디시 실베
def dcbest(html):
    out = []
    for tr in _soup(html).select("tr.ub-content"):
        num = tr.select_one("td.gall_num")
        if not num or not num.get_text(strip=True).isdigit():
            continue  # 공지·설문·광고 제외
        a = tr.select_one("td.gall_tit a[href*='no=']")
        if not a:
            continue
        no = _clean(num.get_text())
        title = _clean(a.get_text(" "))
        cat = None
        m = re.match(r"^\[([^\]]+)\]\s*(.+)$", title)  # [싱갤] 같은 출처 갤러리
        if m:
            cat, title = m.group(1), m.group(2)
        reply = tr.select_one(".reply_num")
        out.append({"title": title,
                    "url": f"https://gall.dcinside.com/board/view/?id=dcbest&no={no}",
                    "murl": f"https://m.dcinside.com/board/dcbest/{no}",
                    "comments": _int(reply.get_text() if reply else None),
                    "cat": cat})
    return out


# ---------------------------------------------------------------- 인스티즈
def instiz(html):
    out = []
    for td in _soup(html).select("td.listsubject"):
        a = td.find("a", href=True)
        if not a or "/pt/" not in a["href"]:
            continue
        a = BeautifulSoup(str(a), "html.parser").a
        cmt = a.select_one(".cmt3, .cmt2, .cmt")
        comments = _int(cmt.get_text()) if cmt else None
        if cmt:
            cmt.decompose()
        url = a["href"].split("?")[0]
        out.append({"title": _clean(a.get_text(" ")), "url": url, "murl": None,
                    "comments": comments, "cat": None})
    return out


# ---------------------------------------------------------------- 네이트판
def pann(html):
    out, seen = [], set()
    for a in _soup(html).select("dt h2 a[href^='/talk/']"):
        if not re.match(r"^/talk/\d+", a["href"]):
            continue
        pid = re.match(r"^/talk/(\d+)", a["href"]).group(1)
        if pid in seen:
            continue
        seen.add(pid)
        rep = a.find_parent("dt").select_one(".reple-num")
        out.append({"title": _clean(a.get("title") or a.get_text()),
                    "url": f"https://pann.nate.com/talk/{pid}",
                    "murl": f"https://m.pann.nate.com/talk/{pid}",
                    "comments": _int(rep.get_text() if rep else None), "cat": None})
    return out


# ---------------------------------------------------------------- 에펨코리아 (PC 수집)
def fmkorea(html):
    out = []
    for a in _soup(html).select("li.li h3.title a"):
        m = re.search(r"document_srl=(\d+)", a.get("href", "")) or re.search(r"^/(?:best/)?(\d{6,})", a.get("href", ""))
        if not m:
            continue
        srl = m.group(1)
        t = a.select_one(".ellipsis-target")
        c = a.select_one(".comment_count")
        li = a.find_parent("li")
        cat = li.select_one(".category a") if li else None
        title = _clean(t.get_text(" ")) if t else re.sub(r"\s*\[\d+\]\s*$", "", _clean(a.get_text(" ")))
        out.append({"title": title,
                    "url": f"https://www.fmkorea.com/{srl}",
                    "murl": f"https://m.fmkorea.com/{srl}",
                    "comments": _int(c.get_text() if c else None),
                    "cat": _clean(cat.get_text()) if cat else None})
    return out


# ---------------------------------------------------------------- 더쿠 (PC 수집)
def theqoo(html):
    out = []
    for tr in _soup(html).select("table tbody tr"):
        if "notice" in (tr.get("class") or []):
            continue
        a = tr.select_one("td.title a[href^='/hot/']")
        if not a or not re.match(r"^/hot/\d+$", a["href"]):
            continue
        reply = tr.select_one("a.replyNum")
        cat = tr.select_one("td.cate")
        out.append({"title": _clean(a.get_text(" ")),
                    "url": "https://theqoo.net" + a["href"], "murl": None,
                    "comments": _int(reply.get_text() if reply else None),
                    "cat": _clean(cat.get_text()) or None if cat else None})
    return out


# ---------------------------------------------------------------- 뽐뿌 (PC 수집)
def ppomppu(html):
    out, seen = [], set()
    for tr in _soup(html).select("tr.baseList"):
        a = next((x for x in tr.select("a.baseList-title") if _clean(x.get_text())), None)
        if not a:
            continue
        q = parse_qs(urlparse(a.get("href", "")).query)
        bid, no = q.get("id", [None])[0], q.get("no", [None])[0]
        if not bid or not no or (bid, no) in seen:
            continue
        seen.add((bid, no))
        reply = tr.select_one(".list_comment2")
        cat = tr.select_one("td.baseList-numb a")
        out.append({"title": _clean(a.get_text(" ")),
                    "url": f"https://www.ppomppu.co.kr/zboard/view.php?id={bid}&no={no}",
                    "murl": f"https://m.ppomppu.co.kr/new/bbs_view.php?id={bid}&no={no}",
                    "comments": _int(reply.get_text() if reply else None),
                    "cat": _clean(cat.get_text()) if cat else None})
    return out


# ---------------------------------------------------------------- SLR클럽
def slrclub(html):
    out, seen = [], set()
    for td in _soup(html).select("td.sbj"):
        a = td.find("a", href=True)
        if not a or "id=best_article" not in a["href"]:
            continue
        no = parse_qs(urlparse(a["href"]).query).get("no", [None])[0]
        if not no or no in seen:
            continue
        seen.add(no)
        m = re.search(r"\[(\d+)\]", td.get_text(" "))
        out.append({"title": _clean(a.get_text(" ")),
                    "url": f"https://www.slrclub.com/bbs/vx2.php?id=best_article&no={no}",
                    "murl": f"https://m.slrclub.com/v/best_article/{no}",
                    "comments": int(m.group(1)) if m else None, "cat": None})
    return out


# ---------------------------------------------------------------- 블라인드 (홈의 '토픽 베스트')
def blind(html):
    out = []
    for art in _soup(html).select("div.topic-list.best div.article"):
        a = art.select_one("a.tit")
        if not a:
            continue
        for em in a.select("em, i"):
            em.decompose()  # '이미지 첨부글' 같은 숨김 표시 제거
        cmt = art.select_one("a.cmt")
        topic = art.select_one(".topic_tit")
        out.append({"title": _clean(a.get_text(" ")),
                    "url": urljoin("https://www.teamblind.com", a["href"]), "murl": None,
                    "comments": _int(cmt.get_text() if cmt else None),
                    "cat": _clean(topic.get_text()) if topic else None})
    return out


# ---------------------------------------------------------------- 사이트 목록
# where: "cloud" = GitHub 서버에서 수집 가능, "local" = 보안검사 때문에 내 PC에서 수집
SOURCES = {
    "ruliweb": {"name": "루리웹", "url": "https://bbs.ruliweb.com/best/all/now", "parse": ruliweb, "where": "cloud"},
    "bobae":   {"name": "보배드림", "url": "https://www.bobaedream.co.kr/list?code=best", "parse": bobae, "where": "cloud"},
    "clien":   {"name": "클리앙", "url": "https://www.clien.net/service/group/clien_all?od=T33", "parse": clien, "where": "cloud"},
    "dcbest":  {"name": "디시 실베", "url": "https://gall.dcinside.com/board/lists/?id=dcbest", "parse": dcbest, "where": "cloud"},
    "instiz":  {"name": "인스티즈", "url": "https://www.instiz.net/pt?srt=3", "parse": instiz, "where": "cloud"},
    "pann":    {"name": "네이트판", "url": "https://pann.nate.com/talk/ranking", "parse": pann, "where": "cloud"},
    "slrclub": {"name": "SLR클럽", "url": "https://www.slrclub.com/bbs/zboard.php?id=best_article", "parse": slrclub, "where": "local"},
    "blind":   {"name": "블라인드", "url": "https://www.teamblind.com/kr/", "parse": blind, "where": "cloud"},
    "fmkorea": {"name": "에펨코리아", "url": "https://www.fmkorea.com/best", "parse": fmkorea, "where": "local"},
    "theqoo":  {"name": "더쿠", "url": "https://theqoo.net/hot", "parse": theqoo, "where": "local"},
    "ppomppu": {"name": "뽐뿌", "url": "https://www.ppomppu.co.kr/hot.php", "parse": ppomppu, "where": "local"},
}
