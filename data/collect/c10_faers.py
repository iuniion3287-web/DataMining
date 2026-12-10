"""openFDA FAERS — 실제 사람에게서 보고된 병용 노출과 발작 이상반응.

답하는 질문: "두 물질이 함께 보고된 보고서에서, 발작이 기대보다 더 자주 보고되었는가?"

이 자료는 **검증용**이다. 분자 수준 DB(PubChem~ClinPGx)로 공통 노드 점수를 매길 때는
쓰지 않는다. 점수를 다 매긴 뒤에만 꺼내 쓰므로 held-out 자료가 된다.

약물 이름을 맞추는 방법 (중요)
  openFDA 의 generic_name 은 염·복합제 형태를 그대로 적는다.
      CODEINE  -> "CODEINE PHOSPHATE", "ACETAMINOPHEN AND CODEINE PHOSPHATE"
      ZOLPIDEM -> "ZOLPIDEM TARTRATE"
  따라서 generic_name.exact 로 조회하면 이런 형태가 전부 빠진다(실제로 15종이 0건이 되었다).
  이 스크립트는 .exact 가 아닌 필드 조회를 써서 염·복합제를 포함한다.
  대신 보고서 수를 직접 세므로(meta.results.total) 한 보고서를 두 번 세는 일이 없다.

수집하는 수 (2x2x2 표)
  n...  전체 보고 수                     n..1  발작 보고 수
  n1..  A 가 있는 보고 수                 n1.1  A + 발작
  n.1.  B 가 있는 보고 수                 n.11  B + 발작
  n11.  A + B                            n111  A + B + 발작

질의 수 = 2 x 물질수 + 2 x 쌍수 + 2.

알려진 한계 (보고서의 한계 절에 적는다)
  * FAERS 는 자발 보고 자료다. 발생률이 아니고 보고 편향이 있다.
  * '함께 보고되었다'가 '함께 복용했다'를 보장하지 않는다.
  * 복합제(예: acetaminophen + codeine)는 두 성분 모두에 계수된다.

출력
  data/db_faers_totals.csv      N, n(event), 사용한 MedDRA 용어
  data/db_faers_event_terms.csv 용어별 보고 수 (정의의 투명성)
  data/db_faers_single.csv      물질별 n(A), n(A,event)
  data/db_faers_cooccur.csv     쌍별 n(A,B), n(A,B,event)
"""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, ENV, fetch, read_csv, write_csv  # noqa: E402

API = "https://api.fda.gov/drug/event.json"
SEIZURE_PTS = ["Seizure", "Generalised tonic-clonic seizure", "Status epilepticus",
               "Partial seizures", "Seizure cluster", "Myoclonic epilepsy",
               "Epilepsy", "Convulsion"]
EVENT_Q = "(" + "+OR+".join(
    f'patient.reaction.reactionmeddrapt.exact:"{p}"' for p in SEIZURE_PTS) + ")"
# .exact 가 아닌 필드 조회 — 염·복합제 형태를 포함한다.
DRUG_F = "patient.drug.openfda.generic_name"


def enc(search: str) -> str:
    """openFDA 검색식 인코딩: 공백과 따옴표만 바꾸고 +, :, ( ) 는 연산자로 남긴다."""
    return search.replace(" ", "%20").replace('"', "%22")


def total(search: str, tag: str) -> tuple[int, str]:
    """조건에 맞는 보고서 수. 결과가 없으면 openFDA 는 404 를 주고, 그것은 0 을 뜻한다."""
    d, ret = fetch(f"{API}?search={enc(search)}&limit=1", tag=tag, pause=0.06)
    try:
        return int(d["meta"]["results"]["total"]), ret
    except Exception:  # noqa: BLE001
        return 0, ret


def drug_q(name: str) -> str:
    return f'{DRUG_F}:"{name.upper()}"'


def main() -> None:
    if not ENV.get("OPENFDA_API_KEY"):
        print("  ! OPENFDA_API_KEY 가 없다. .env.example 을 보고 .env 를 만든다.")
        print("    키가 없어도 data/raw_cache/ 의 원응답으로 재현된다.")

    subs = [s for s in read_csv(DATA / "substances.csv") if s["faers_name"]]
    print(f"  {len(subs)} substances have a FAERS generic_name mapping")

    n_all, ret = total("_exists_:patient.drug", "faers_total")
    n_evt, _ = total(EVENT_Q, "faers_total")
    print(f"  total reports N = {n_all:,} ; seizure-type reports = {n_evt:,}")

    pt_rows = []
    for pt in SEIZURE_PTS:
        n, r = total(f'patient.reaction.reactionmeddrapt.exact:"{pt}"', "faers_pt")
        pt_rows.append({"meddra_pt": pt, "n_reports": n,
                        "present_in_faers": "yes" if n else "no",
                        "db": "openFDA FAERS", "record_id": pt,
                        "source_url": "https://open.fda.gov/apis/drug/event/", "retrieved": r})
    write_csv(DATA / "db_faers_event_terms.csv", pt_rows)

    write_csv(DATA / "db_faers_totals.csv", [{
        "n_reports_total": n_all, "n_reports_with_seizure_event": n_evt,
        "seizure_meddra_pts": "; ".join(SEIZURE_PTS),
        "drug_field": DRUG_F + "  (not .exact: includes salt and combination forms)",
        "db": "openFDA FAERS (drug/event)", "record_id": "aggregate",
        "source_url": "https://open.fda.gov/apis/drug/event/", "retrieved": ret,
    }])

    # ---- 물질별 ----
    single = []
    for s in subs:
        a = s["faers_name"]
        n_a, r1 = total(drug_q(a), "faers_single")
        n_ae, _ = total(f"{drug_q(a)}+AND+{EVENT_Q}", "faers_single")
        single.append({
            "ids_code": s["ids_code"], "incb_name": s["incb_name"], "faers_name": a,
            "n_reports_with_drug": n_a, "n_reports_with_drug_and_seizure": n_ae,
            "pct_seizure": round(100 * n_ae / n_a, 3) if n_a else "",
            "usable": "yes" if n_a else "no",
            "db": "openFDA FAERS", "record_id": a,
            "source_url": f"https://api.fda.gov/drug/event.json?search={enc(drug_q(a))}",
            "retrieved": r1,
        })
        print(f"  {a:20} n(A)={n_a:8,}  n(A,seizure)={n_ae:7,}"
              + ("" if n_a else "   ! no reports"))
    write_csv(DATA / "db_faers_single.csv", single)

    # ---- 쌍별: 각 쌍을 직접 조회한다 ----
    usable = [s for s in subs if next(x for x in single
                                      if x["ids_code"] == s["ids_code"])["n_reports_with_drug"]]
    pairs = list(combinations(usable, 2))
    print(f"  querying {len(pairs)} pairs directly ({len(pairs)*2} requests)")
    cooc = []
    for i, (sa, sb) in enumerate(pairs, 1):
        a, b = sa["faers_name"], sb["faers_name"]
        both = f"{drug_q(a)}+AND+{drug_q(b)}"
        n_ab, r = total(both, "faers_pair")
        n_abe, _ = total(f"{both}+AND+{EVENT_Q}", "faers_pair")
        cooc.append({
            "ids_a": sa["ids_code"], "drug_a": a,
            "ids_b": sb["ids_code"], "drug_b": b,
            "n_ab": n_ab, "n_ab_seizure": n_abe,
            "source": "direct per-pair query (report counts, no salt-form summing)",
            "db": "openFDA FAERS", "record_id": f"{a}|{b}",
            "source_url": f"https://api.fda.gov/drug/event.json?search={enc(both)}",
            "retrieved": r,
        })
        if i % 50 == 0:
            print(f"    {i}/{len(pairs)} pairs")
    write_csv(DATA / "db_faers_cooccur.csv", cooc)
    nz = sum(1 for c in cooc if c["n_ab_seizure"] >= 3)
    print(f"  pairs with >=3 co-reported seizure cases: {nz}/{len(cooc)}")


if __name__ == "__main__":
    main()
