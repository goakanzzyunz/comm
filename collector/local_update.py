"""내 PC에서 에펨코리아·더쿠·뽐뿌를 수집해 GitHub에 올리는 스크립트.

GitHub 서버는 이 세 사이트의 보안 검사에 막히기 때문에, 집 PC(가정용 인터넷)에서 대신 수집한다.
윈도우 작업 스케줄러로 20~30분마다 실행되게 해 두면 된다 (README 참고).
PC가 꺼져 있으면 이 세 곳만 마지막 목록에서 멈추고, 나머지 6곳은 계속 갱신된다.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["docs/data/fmkorea.json", "docs/data/theqoo.json", "docs/data/ppomppu.json",
         "docs/data/slrclub.json"]


def git(*args, check=True):
    return subprocess.run(["git", *args], cwd=ROOT, check=check,
                          capture_output=True, text=True, encoding="utf-8")


def main():
    git("pull", "--rebase", "--autostash", "-q")
    subprocess.run([sys.executable, str(ROOT / "collector" / "collect.py"), "--where", "local"],
                   cwd=ROOT, check=False)
    git("add", *FILES)
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        print("바뀐 내용 없음")
        return
    git("commit", "-q", "-m", "PC 수집: 에펨·더쿠·뽐뿌")
    for _ in range(3):  # GitHub 쪽 커밋과 겹치면 다시 받아서 재시도
        if git("push", "-q", check=False).returncode == 0:
            print("GitHub에 올림")
            return
        git("pull", "--rebase", "-q", check=False)
    print("push 실패 - 인터넷 연결이나 GitHub 로그인을 확인하세요")


if __name__ == "__main__":
    main()
