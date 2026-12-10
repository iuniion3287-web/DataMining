"""ClinicalTrials.gov (API v2) — 이 물질이 어떤 질환 조건에서 연구되었는가.

답하는 질문: "이 통제물질은 사람 대상 연구에서 어떤 조건(질환)과 함께 등록되었는가?
             그 조건 중 정신·신경질환은 무엇인가?"

이 자료는 '물질이 그 질환을 일으킨다'는 뜻이 아니다. 연구 맥락을 보여줄 뿐이다.
추가 점수 항목(정신질환 연관성)에서 CTD의 문헌 근거와 나란히 놓고 해석한다.

출력
  data/db_clinicaltrials_conditions.csv
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, q, read_csv, write_csv  # noqa: E402

URL = ("https://clinicaltrials.gov/api/v2/studies?query.intr={name}"
       "&pageSize=1000&countTotal=true"
       "&fields=NCTId,BriefTitle,Condition,OverallStatus,Phase")

# 조건 이름을 정신질환으로 분류하는 키워드. 분석자가 정한 규칙이므로 보고서에 적는다.
PSYCH_KEYWORDS = [
    "depress", "anxiet", "anxious", "schizo", "psychos", "psychot", "bipolar",
    "ptsd", "post-traumatic stress", "obsessive", "panic", "adhd",
    "attention deficit", "autism", "mental", "psychiatric", "mood disorder",
    "substance use", "substance-related", "addiction", "dependence", "abuse",
    "withdrawal", "craving", "insomnia", "sleep disorder", "suicid",
]


def is_psych(cond: str) -> bool:
    c = cond.lower()
    return any(k in c for k in PSYCH_KEYWORDS)


def main() -> None:
    subs = read_csv(DATA / "substances.csv")
    rows = []

    for s in subs:
        name = s["incb_name"].strip().lower()
        d, ret = fetch(URL.format(name=q(name)), tag="ctgov", pause=0.4)
        studies = (d or {}).get("studies") or []
        total = (d or {}).get("totalCount", len(studies))

        counts: Counter = Counter()
        nct_of: dict[str, str] = {}
        for st in studies:
            ps = st.get("protocolSection", {})
            nct = ps.get("identificationModule", {}).get("nctId", "")
            for c in ps.get("conditionsModule", {}).get("conditions", []) or []:
                counts[c] += 1
                nct_of.setdefault(c, nct)

        for cond, n in counts.most_common():
            rows.append({
                "ids_code": s["ids_code"], "incb_name": s["incb_name"],
                "query_intervention": name,
                "condition": cond, "n_studies": n,
                "is_psychiatric_or_neuro": "yes" if is_psych(cond) else "no",
                "studies_returned": len(studies), "studies_total_reported": total,
                "example_nct_id": nct_of.get(cond, ""),
                "link_type": "observed",
                "db": "ClinicalTrials.gov (API v2)",
                "record_id": nct_of.get(cond, ""),
                "source_url": f"https://clinicaltrials.gov/study/{nct_of.get(cond,'')}",
                "retrieved": ret,
            })
        npsy = sum(1 for r in rows if r["ids_code"] == s["ids_code"] and r["is_psychiatric_or_neuro"] == "yes")
        print(f"  {s['incb_name']:20} studies={len(studies):5} conditions={len(counts):4} psych={npsy:4}")

    write_csv(DATA / "db_clinicaltrials_conditions.csv", rows)


if __name__ == "__main__":
    main()
