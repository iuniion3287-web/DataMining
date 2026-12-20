"""생성된 보고서가 SKILL.md 의 분량·문체·구조 규칙을 지키는지 점검한다.

    python skill/evidence-report/check_report.py report/report.docx

보고서 문장을 사람이 직접 고치는 대신, 이 점검에 걸린 항목을 SKILL.md 의 규칙으로
되먹여 다시 생성하는 것이 이 프로젝트의 규칙이다.
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

MAX_PAGES = 20
MAX_SENTENCES_PER_PARA = 3
MAX_WORDS_PER_SENTENCE = 25

BANNED = [
    "significantly", "proves", "clearly demonstrates", "novel", "comprehensive",
    "robust", "crucial", "it is important to note", "delve", "leverage",
    "underscore", "cutting-edge", "state-of-the-art", "paradigm", "holistic",
    "seamless", "unprecedented", "game-chang", "pivotal", "myriad",
]
REQUIRED_SECTIONS = [
    ("databases", r"database"),
    ("joining method", r"join|link|integrat"),
    ("results", r"result"),
    ("attempts/mistakes", r"attempt|mistake|improve"),
    ("limitations", r"limitation"),
    ("references", r"reference"),
]


def word_pages(path: Path) -> int | None:
    """Word 가 조판한 실제 쪽수. Word 가 없으면 None 을 돌려준다.

    글자 수로 쪽을 추정하면 표의 행 여백과 그림 높이를 반영하지 못해 어긋난다.
    20쪽 이하는 과제의 하드 요건이므로, 가능하면 실제 값으로 점검한다.
    """
    try:
        import win32com.client as win32
    except Exception:  # noqa: BLE001
        return None
    word = None
    try:
        word = win32.gencache.EnsureDispatch("Word.Application")
        word.Visible = False
        doc = word.Documents.Open(str(path), ReadOnly=True)
        doc.Repaginate()
        n = int(doc.Content.Information(4))      # wdNumberOfPagesInDocument
        doc.Close(False)
        return n
    except Exception:  # noqa: BLE001
        return None
    finally:
        if word is not None:
            try:
                word.Quit()
            except Exception:  # noqa: BLE001
                pass


def load(path: Path) -> tuple[list[str], list[str], int]:
    """(본문 문단, 표 칸 글자, 추정 쪽수)"""
    if path.suffix.lower() == ".docx":
        from docx import Document
        doc = Document(str(path))
        paras = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        # 표 안의 글자도 분량에 들어간다
        cells = [c.text.strip() for t in doc.tables for r in t.rows for c in r.cells]
        tbl_chars = sum(len(c) for c in cells)
        # 표 칸의 글자도 금지표현·영문 여부 점검 대상이다. 예전에는 본문만 보느라
        # 한글로 된 시도 기록표가 그대로 들어간 것을 놓쳤다. 다만 문단 길이 규칙은
        # 산문에만 적용하므로, 표 칸은 뒤에서 is_prose 가 걸러낸다.
        cell_paras = [c for c in cells if c]
        body = sum(len(p) for p in paras) + tbl_chars
        n_imgs = len(doc.inline_shapes)
        # 10.5pt 본문 기준 한 쪽에 약 3200자, 그림 한 장은 약 0.33쪽.
        # 어디까지나 어림값이다. Word 가 있으면 실제 조판 결과를 쓴다.
        pages = max(1, round(body / 3200 + n_imgs * 0.33 + 0.5))
        real = word_pages(path)
        return paras, cell_paras, real if real else pages
    text = path.read_text(encoding="utf-8", errors="replace")
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    return paras, [], max(1, round(len(text) / 3200 + 0.5))


def sentences(p: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", p) if s.strip()]


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: python skill/evidence-report/check_report.py report/report.docx")
        return 2
    path = Path(sys.argv[1])
    if not path.is_absolute():
        path = ROOT / path
    if not path.exists():
        print(f"FAIL: 보고서 파일이 없다: {path}")
        return 1

    paras, cells, pages = load(path)
    # 금지표현·영문 여부는 표 칸까지 본다. 문단 길이 규칙은 본문 산문에만 적용한다.
    text = "\n".join(paras + cells)
    low = text.lower()
    fails, warns = [], []

    print("=" * 70)
    print(f"report: {path.name}")
    print("=" * 70)

    # 1 분량
    status = "OK" if pages <= MAX_PAGES else "FAIL"
    print(f"  pages (Word)             {pages:>4}  / {MAX_PAGES}   {status}")
    if pages > MAX_PAGES:
        fails.append(f"분량 초과 (약 {pages}쪽). SKILL.md 6절의 쪽 예산을 줄인다.")

    # 1-b 글과 표·그림의 균형. 채점 기준이 "글을 줄이고 시각화와 표를 배치"이므로
    # 비율을 숫자로 본다. 캡션은 표·그림에 딸린 설명이라 글 쪽에 넣지 않는다.
    cap_chars = sum(len(s) for s in paras if re.match(r"^(Table|Figure)\s+\d+\.", s))
    prose_chars = sum(len(s) for s in paras) - cap_chars
    tbl_chars2 = sum(len(s) for s in cells)
    total_chars = prose_chars + cap_chars + tbl_chars2
    share = 100 * prose_chars / total_chars if total_chars else 0
    status2 = "OK" if share <= 50 else ("WARN" if share <= 60 else "FAIL")
    print(f"  prose share              {share:>4.0f}%  / 50   {status2}")
    if status2 == "FAIL":
        fails.append(f"본문이 전체 글자의 {share:.0f}% 다. 표가 이미 보여주는 사실을 "
                     "본문에서 빼고 해석만 남긴다.")
    elif status2 == "WARN":
        warns.append(f"prose is {share:.0f}% of the text")

    # 2 금지 표현
    # 따옴표·역따옴표 안은 **인용**이다. 시도 기록이 "금지 표현 'robust' 가 남았다"고
    # 적으면 그 단어를 쓴 것이 아니라 가리킨 것이므로 검사에서 뺀다.
    def unquoted(s: str) -> str:
        return re.sub(r"`[^`]*`|\"[^\"]*\"|'[^']*'|\u2018[^\u2019]*\u2019|\u201c[^\u201d]*\u201d",
                      " ", s)

    low_unquoted = "\n".join(unquoted(s) for s in paras + cells).lower()
    hits = [w for w in BANNED if w in low_unquoted]
    print(f"  banned expressions       {len(hits):>4}        {'OK' if not hits else 'FAIL'}")
    for w in hits:
        n = low_unquoted.count(w)
        print(f"      '{w}' x{n}")
    if hits:
        fails.append(f"금지 표현 {len(hits)}종. SKILL.md 6절 금지 목록을 확인한다.")

    # 3 문단 길이 — '3문장 이하' 는 본문 산문에 대한 규칙이다.
    # 캡션(Figure n. / Table n.)과 참고문헌 항목(저자 (연도). 제목.)은 본문이 아니므로 뺀다.
    def is_prose(p: str) -> bool:
        if re.match(r"^(Figure|Table)\s+\d+\.", p):
            return False
        # 참고문헌 항목. 저자가 20명이 넘는 논문도 있어 길이 제한을 두지 않는다.
        if re.match(r"^[A-Z][^()]*\(\d{4}\)\.", p):
            return False
        return True

    body_paras = [p for p in paras if is_prose(p)]
    longp = [p for p in body_paras
             if len(sentences(p)) > MAX_SENTENCES_PER_PARA and len(p) > 160]
    n_skipped = len(paras) - len(body_paras)
    print(f"  (captions/references excluded from the paragraph rule: {n_skipped})")
    print(f"  paragraphs > {MAX_SENTENCES_PER_PARA} sentences {len(longp):>4}        "
          f"{'OK' if not longp else 'WARN'}")
    for p in longp[:3]:
        print(f"      {p[:88]}…")
    if longp:
        warns.append(f"{len(longp)} paragraphs exceed {MAX_SENTENCES_PER_PARA} sentences")

    # 4 문장 길이
    longs = [s for p in paras for s in sentences(p) if len(s.split()) > MAX_WORDS_PER_SENTENCE]
    print(f"  sentences > {MAX_WORDS_PER_SENTENCE} words     {len(longs):>4}        "
          f"{'OK' if len(longs) <= 5 else 'WARN'}")
    for s in longs[:3]:
        print(f"      {s[:88]}…")
    if len(longs) > 5:
        warns.append(f"{len(longs)} sentences exceed {MAX_WORDS_PER_SENTENCE} words")

    # 5 필수 절
    print("  required sections")
    for label, pat in REQUIRED_SECTIONS:
        ok = re.search(pat, low) is not None
        print(f"      {label:20} {'OK' if ok else 'MISSING'}")
        if not ok:
            fails.append(f"필수 절 누락: {label}")

    # 4-a 지시문 누수. 교정 패스에 넣은 문구가 본문에 되돌아온 적이 있다.
    echo_pat = re.compile(r"Spelled-out numbers found|Fix these problems|"
                          r"Reformat this section|Translate th\w+ rows?|^Section '", re.M)
    echoes = [p[:70] for p in body_paras if echo_pat.search(p)]
    print(f"  prompt text in report    {len(echoes):>4}        "
          f"{'OK' if not echoes else 'FAIL'}")
    for e in echoes[:3]:
        print(f"      {e}…")
    if echoes:
        fails.append(f"생성 지시문이 보고서에 섞였다 ({len(echoes)}건). "
                     "교정 패스의 출력에서 지시문 줄을 떼어낸다.")

    # 4-a-2 같은 줄이 잇달아 두 번 찍힌 경우.
    # 조판기가 절 제목을 달고 본문도 제목으로 시작하면 제목이 두 번 보인다.
    # 3.6 절이 그렇게 나갔다. 생성 직후 한 번만 떼고 이후 교정 패스를 다시 보지
    # 않은 것이 원인이었으므로, 결과물에서도 잰다.
    dups = [paras[i][:70] for i in range(1, len(paras))
            if paras[i].strip() and paras[i].strip() == paras[i - 1].strip()]
    print(f"  repeated paragraphs      {len(dups):>4}        "
          f"{'OK' if not dups else 'FAIL'}")
    for e in dups[:3]:
        print(f"      {e}…")
    if dups:
        fails.append(f"같은 문단이 잇달아 두 번 ({len(dups)}건). 본문이 절 제목으로 "
                     "시작하지 않는지 본다. strip_echo 에 heading 을 넘긴다.")

    # 4-b 본문의 번호 참조. 표·그림 번호는 조판기가 매기므로 생성 모델은 알 수 없다.
    # 전에는 본문이 "Table 3" 이라 썼는데 실제로는 Table 6 이었다.
    numrefs = sorted({m.group(0) for p in body_paras
                      for m in re.finditer(r"\b(?:Table|Figure)\s+\d+", p)})
    print(f"  numbered refs in prose   {len(numrefs):>4}        "
          f"{'OK' if not numrefs else 'FAIL'}")
    if numrefs:
        print(f"      {', '.join(numrefs[:8])}")
        fails.append(f"본문이 표·그림 번호를 직접 적었다 ({', '.join(numrefs[:5])}). "
                     "번호는 조판기가 매기므로 본문에서는 쓰지 않는다.")

    # 4-c 내부 식별자. 사실 묶음의 표 머리글은 조판용 이름이지 읽는 사람의 낱말이
    # 아니다. 본문이 'auc_idf 0.5009' 라고 적은 적이 있다. 경로·URL 안의 이름은
    # 참고문헌이나 자료 안내로 쓰이므로 뺀다.
    ident_re = re.compile(r"(?<![/._\w])[a-z]+(?:_[a-z0-9]+)+(?![\w./])")
    idents = sorted({m.group(0) for p in body_paras if "http" not in p
                     for m in ident_re.finditer(p)})
    print(f"  internal identifiers     {len(idents):>4}        "
          f"{'OK' if not idents else 'FAIL'}")
    if idents:
        print(f"      {', '.join(idents[:8])}")
        fails.append(
            f"본문에 내부 식별자가 섞였다 ({', '.join(idents[:5])}). 열 이름이 아니라 "
            "그 열이 뜻하는 바를 낱말로 쓴다. 사실 묶음의 지시를 고친다.")

    # 5-a 영어로 풀어 쓴 수. 'two hundred twenty-two' 가 'twenty-two' 로 바뀐 적이 있다.
    # one~ten 은 일상 표현이라 막지 않는다. 표 칸과 캡션은 제외한다(본문 규칙).
    num_re = re.compile(
        r"\b(?:eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
        r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million)\b",
        re.I)
    spelled = sorted({m.group(0).lower() for p in paras for m in num_re.finditer(p)})
    print(f"  spelled-out numbers      {len(spelled):>4}        "
          f"{'OK' if not spelled else 'FAIL'}")
    if spelled:
        print(f"      {', '.join(spelled[:8])}")
        fails.append(f"수를 영어 단어로 풀어 씀 {len(spelled)}종: {', '.join(spelled[:5])}. "
                     "SKILL.md 6절(수는 아라비아 숫자)을 확인한다.")

    # 5-b 물질 이름 철자. 생성 모델이 ALPRAZOLAM 을 'Alprrazolam' 으로 쓴 적이 있다.
    # 틀린 물질 이름은 보고서를 추적 불가능하게 만들므로 FAIL 로 본다.
    import csv as _csv
    import difflib
    sub_path = ROOT / "data" / "substances.csv"
    if sub_path.exists():
        with open(sub_path, encoding="utf-8-sig") as f:
            known = {r[c].strip().lower()
                     for r in _csv.DictReader(f)
                     for c in ("incb_name", "faers_generic_name")
                     if r.get(c, "").strip()}
        known = {n for n in known if n.isalpha() and len(n) >= 6}
        seen = {w.lower() for w in re.findall(r"[A-Za-z]{6,}", text)}
        typos = []
        for w in sorted(seen - known):
            near = difflib.get_close_matches(w, known, n=1, cutoff=0.9)
            if near and near[0] != w:
                typos.append((w, near[0]))
        print(f"  substance-name typos     {len(typos):>4}        "
              f"{'OK' if not typos else 'FAIL'}")
        for w, n in typos[:5]:
            print(f"      '{w}' -> '{n}'")
        if typos:
            fails.append(f"물질 이름 철자 오류 {len(typos)}건: "
                         + ", ".join(f"{w}->{n}" for w, n in typos[:5]))

    # 6 출처 없는 주장 신호
    if "http" not in low:
        fails.append("URL 이 하나도 없다. 참고문헌에 출처 URL 을 넣는다.")
    print(f"  URLs present             {'OK' if 'http' in low else 'FAIL'}")

    # 7 검정 결과가 보고서에 실렸는가
    # 본문은 표가 보여주는 수를 되풀이하지 않는다는 규칙(6절)이 있으므로, 그 표를
    # 조판하지 않으면 효과크기와 p 값이 본문에도 표에도 없이 사라진다. 실제로
    # 정신질환 검정의 OR 과 p 가 그렇게 빠진 적이 있다. 그래서 검정 표의 값이
    # 보고서 어딘가에 실제로 나타나는지 본다.
    flat = re.sub(r"[\s,]+", " ", text)
    missing: list[str] = []
    for tpath in sorted((ROOT / "experiment" / "tables").glob("*_test.csv")):
        rows = list(csv.DictReader(
            tpath.read_text(encoding="utf-8-sig").splitlines()))
        for row in rows:
            for col in ("odds_ratio", "fisher_p"):
                v = (row.get(col) or "").strip()
                if v and v not in flat:
                    missing.append(f"{tpath.name}:{col}={v}")
    print(f"  test results in report   {'OK' if not missing else 'FAIL'}"
          f"        ({len(missing)} missing)")
    if missing:
        fails.append(
            f"검정 결과 {len(missing)}개가 보고서에 없다 ({', '.join(missing[:4])}). "
            "그 표를 typeset.py 의 해당 절에 조판하거나, 본문에 수를 쓰도록 "
            "사실 묶음의 지시를 고친다.")

    # 8 영문 여부
    # 역따옴표 안은 파일명·식별자다. 수업 자료 파일명(INCB_PubChem_대조표.xlsx)처럼
    # 한국어 이름을 그대로 적어야 추적이 되므로 영문 여부 점검에서 뺀다.
    # 역따옴표를 **문단·표칸마다 따로** 지운다. 이어붙인 글 전체에 한 번에 적용하면
    # 한 칸의 역따옴표와 다음 칸의 역따옴표가 짝지어져 그 사이 내용이 통째로 사라진다.
    hangul = sum(len(re.findall(r"[가-힣]", re.sub(r"`[^`]*`", "", s)))
                 for s in paras + cells)
    print(f"  Korean characters        {hangul:>4}        {'OK' if hangul == 0 else 'FAIL'}")
    if hangul:
        fails.append(f"보고서에 한글 {hangul}자. 보고서는 영문이어야 한다.")

    print("=" * 70)
    if fails:
        print(f"RESULT: FAIL ({len(fails)})")
        for s in fails:
            print("  ! " + s)
        print("\n보고서를 직접 고치지 말고 SKILL.md 의 규칙을 고쳐 다시 생성한다.")
    else:
        print("RESULT: PASS")
    for s in warns:
        print("  - " + s)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
