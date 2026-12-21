"""내 PC에서 에펨코리아·더쿠·뽐뿌·SLR클럽을 수집해 GitHub에 올리는 스크립트.

이 사이트들은 GitHub 서버(해외 IP)의 접속을 막기 때문에, 집 PC에서 대신 수집한다.
작업 스케줄러가 30분마다 pythonw(창 없이)로 실행한다. 기록은 collector/local_log.txt.
PC가 꺼져 있으면 이 사이트들만 마지막 목록에서 멈추고, 나머지는 계속 갱신된다.
"""
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "collector" / "local_log.txt"
FILES = ["docs/data/fmkorea.json", "docs/data/theqoo.json", "docs/data/ppomppu.json",
         "docs/data/slrclub.json"]
NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0  # git 창이 깜빡이지 않게

if sys.stdout is None:  # pythonw로 실행되면 출력할 곳이 없으니 로그 파일로
    if LOG.exists() and LOG.stat().st_size > 500_000:
        LOG.write_text("", encoding="utf-8")  # 너무 커지면 비움
    sys.stdout = sys.stderr = open(LOG, "a", encoding="utf-8")


def git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, check=check, capture_output=True,
                          text=True, encoding="utf-8", creationflags=NO_WINDOW)


def main():
    print(f"\n[{datetime.now():%m-%d %H:%M}] 시작", flush=True)
    git("pull", "--rebase", "--autostash", "-q", check=False)
    subprocess.run([sys.executable, str(ROOT / "collector" / "collect.py"), "--where", "local"],
                   cwd=ROOT, check=False, stdout=sys.stdout, stderr=sys.stderr,
                   creationflags=NO_WINDOW, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
    git("add", *FILES)
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        print("바뀐 내용 없음", flush=True)
        return
    git("commit", "-q", "-m", "PC 수집: 에펨·더쿠·뽐뿌·SLR")
    for _ in range(3):  # GitHub 쪽 커밋과 겹치면 다시 받아서 재시도
        r = git("push", "-q", check=False)
        if r.returncode == 0:
            print("GitHub에 올림", flush=True)
            return
        git("pull", "--rebase", "-q", check=False)
    print("push 실패 - 인터넷 연결이나 GitHub 로그인을 확인하세요\n" + r.stderr, flush=True)


if __name__ == "__main__":
    main()
