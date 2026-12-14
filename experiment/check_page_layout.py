"""쪽마다 무엇이 들어 있는지 센다.

가독성은 전체 비율이 아니라 **쪽 단위 구성**에서 드러난다.
글만 가득한 쪽이 이어지면 비율이 좋아도 읽기 나쁘다.
"""
import re
import sys
from collections import defaultdict

import win32com.client as win32

PG = 3


def main() -> int:
    w = win32.gencache.EnsureDispatch("Word.Application")
    w.Visible = False
    d = w.Documents.Open(sys.argv[1], ReadOnly=True)
    d.Repaginate()
    total = int(d.Content.Information(4))

    prose = defaultdict(int)      # 산문 줄 수(문단당 글자/90 로 환산)
    caps = defaultdict(int)
    for p in d.Paragraphs:
        t = p.Range.Text.strip()
        if not t:
            continue
        pg = int(p.Range.Information(PG))
        if re.match(r"^(Table|Figure)\s+\d+\.", t):
            caps[pg] += 1
        elif p.Range.Tables.Count == 0:
            prose[pg] += max(1, len(t) // 90)

    figs = defaultdict(int)
    for s in d.InlineShapes:
        figs[int(s.Range.Information(PG))] += 1
    tabs = defaultdict(int)
    for t in d.Tables:
        tabs[int(t.Range.Information(PG))] += 1
    d.Close(False)
    w.Quit()

    print(f"총 {total}쪽.  쪽마다: 산문줄 / 그림 / 표 / 캡션")
    worst = []
    for pg in range(1, total + 1):
        bar = "█" * min(prose[pg], 42)
        mark = ""
        if not figs[pg] and not tabs[pg]:
            mark = "  <- 그림도 표도 없는 쪽"
            worst.append(pg)
        print(f"  p{pg:2}  {prose[pg]:3}줄 {figs[pg]}그림 {tabs[pg]}표 {caps[pg]}캡션  {bar}{mark}")
    print(f"\n글만 있는 쪽: {worst if worst else '없음'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
