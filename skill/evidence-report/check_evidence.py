"""SKILL.md 2절의 근거 점검을 자동으로 수행한다.

보고서를 쓰기 전에 실행한다. 통과하지 못한 항목은 보고서의 Limitations 에 적는다.

    python skill/evidence-report/check_evidence.py
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
TAB = ROOT / "experiment" / "tables"

# 출처 추적에 필요한 열. 파일 종류마다 '추적 가능'의 뜻이 다르므로 규칙을 나눈다.
REQUIRED = ["db", "record_id", "source_url", "retrieved"]

# DB 추출본이 아닌 파일은 각자의 추적 규칙을 쓴다.
SPECIAL = {
    # 수업 제공 자료에서 고른 대상 목록
    "substances.csv":                 ["source_db", "source_url", "retrieved"],
    # 분석자가 만든 연결표. 근거 문장과 출처 링크가 있어야 한다.
    "map_aop_mie_genes.csv":          ["link_type", "justification", "source_url", "curator"],
    "map_antiseizure_indication.csv": ["antiseizure_indication", "basis", "curator"],
    # 문헌 목록. 저자·연도·제목과 DOI 가 있어야 한다.
    "literature.csv":                 ["authors", "year", "title", "doi", "verification"],
    # 집계 결과. 행 단위 URL 대신 totals 에 질의가 남는다.
    "db_faers_cooccur.csv":           ["db", "record_id", "source_url", "retrieved"],
    "db_faers_event_terms.csv":       ["db", "record_id", "source_url", "retrieved"],
    "db_clinpgx_coverage.csv":        ["ids_code", "status", "retrieved"],
}


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> int:
    problems: list[str] = []
    notes: list[str] = []

    files = sorted(p for p in DATA.glob("*.csv"))
    if not files:
        print("FAIL: data/*.csv 가 없다. 먼저 python run_all.py --collect 를 실행한다.")
        return 1

    print("=" * 72)
    print("1) 행마다 DB·레코드 ID·출처 URL·조회일이 있는가")
    print("=" * 72)
    for p in files:
        rows = rd(p)
        if not rows:
            notes.append(f"{p.name}: 0 rows")
            continue
        cols = set(rows[0].keys())
        need = SPECIAL.get(p.name, REQUIRED)
        kind = "analyst/aggregate rule" if p.name in SPECIAL else "db extract rule"
        missing_cols = [c for c in need if c not in cols]
        if missing_cols:
            problems.append(f"{p.name}: 열 없음 {missing_cols}")
            print(f"  {p.name:36} {len(rows):6} rows   FAIL 열 없음 {missing_cols}")
            continue
        bad = [i for i, r in enumerate(rows, 2)
               if not all(str(r.get(c, "")).strip() for c in need)]
        if bad:
            problems.append(f"{p.name}: {len(bad)} rows 출처 불완전 (예: line {bad[:5]})")
            print(f"  {p.name:36} {len(rows):6} rows   WARN {len(bad)} rows 출처 불완전")
        else:
            print(f"  {p.name:36} {len(rows):6} rows   OK   [{kind}]")

    print()
    print("=" * 72)
    print("2) 측정 조건(종·단위)이 적혀 있는가  [ChEMBL 활성]")
    print("=" * 72)
    act = DATA / "db_chembl_activity.csv"
    if act.exists():
        rows = rd(act)
        no_unit = [r for r in rows if not r.get("standard_units")]
        no_org = [r for r in rows if not r.get("organism")]
        print(f"  activities                      {len(rows):6} rows")
        print(f"    units missing                 {len(no_unit):6}  -> 'condition not stated', 결론에서 제외")
        print(f"    organism missing              {len(no_org):6}")
        if no_unit:
            notes.append(f"db_chembl_activity.csv: {len(no_unit)} rows have no unit")
    else:
        problems.append("db_chembl_activity.csv 없음")

    print()
    print("=" * 72)
    print("3) 인용 불가(Do not cite) 자료를 근거로 쓰고 있지 않은가")
    print("=" * 72)
    aops = DATA / "db_aopwiki_aops.csv"
    if aops.exists():
        for r in rd(aops):
            flag = "구조 설명에만 사용" if r["citable"] == "no" else "근거로 사용 가능"
            print(f"  AOP {r['aop_id']:4} citable={r['citable']:3} tier={r['evidence_tier']:18} {flag}")
            if r["citable"] == "no":
                notes.append(f"AOP {r['aop_id']} is marked 'Do not cite' - structure only")
    else:
        problems.append("db_aopwiki_aops.csv 없음")

    print()
    print("=" * 72)
    print("4) 관측(observed)과 추론(inferred)이 구분되어 있는가")
    print("=" * 72)
    nl = TAB / "nodes_long.csv"
    if nl.exists():
        from collections import Counter
        rows = rd(nl)
        c = Counter((r["node_type"], r["link_type"]) for r in rows)
        for (t, lt), n in sorted(c.items()):
            print(f"  {t:12} {lt:9} {n:7}")
        if not any(lt == "inferred" for _, lt in c):
            notes.append("nodes_long.csv 에 inferred 행이 없다 - 분석자 연결이 표시되지 않았다")
    else:
        problems.append("experiment/tables/nodes_long.csv 없음 (e01 을 먼저 실행)")

    print()
    print("=" * 72)
    if problems:
        print(f"RESULT: {len(problems)} 건의 문제. 보고서의 Limitations 에 적는다.")
        for s in problems:
            print("  ! " + s)
    else:
        print("RESULT: 근거 점검 통과.")
    if notes:
        print(f"\n기록해 둘 사항 {len(notes)}건:")
        for s in notes:
            print("  - " + s)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
