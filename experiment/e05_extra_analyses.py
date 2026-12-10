"""추가 점수 두 항목. 각 분석은 그림 하나와 표 하나로 끝낸다(분량 절약).

A. 정신질환 연관성
   질문: "두 물질이 같은 정신질환 노드에 함께 연결되는가? 그 노드를 더하면 순위가 바뀌는가?"
   자료: CTD 질환(직접 근거 행, MeSH 범주가 Mental disorder 또는 Substance-related disorder)
         + ClinicalTrials.gov 의 연구 조건
   주의: CTD의 '물질-질환 연관'은 그 물질이 질환을 일으킨다는 뜻이 아니다.
         치료 목적 연구와 독성 보고가 같은 범주에 들어온다. 보고서에 적는다.

B. 개인별 부작용 차이
   질문: "두 물질이 같은 다형성 대사효소를 공유하는가?"
   자료: ClinPGx/CPIC 유전자-약물 쌍
   해석: 두 물질이 같은 다형성 효소(CYP2D6 등)로 대사되면, 그 효소의 유전형에 따라
         두 물질의 노출이 같은 방향으로 함께 변한다. 즉 조합의 위험이 사람마다 다르다.
         CPIC 근거 등급 A/B 인 쌍만 결론에 쓴다.

출력
  experiment/tables/extra_psychiatric.csv
  experiment/tables/extra_pharmacogenomic.csv
"""
from __future__ import annotations

import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"

PSYCH_CATEGORIES = {"Mental disorder", "Substance-related disorder"}


def rd(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def wr(p: Path, rows: list[dict]) -> None:
    if not rows:
        print(f"  (빈 결과: {p.name})")
        return
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {p.name} ({len(rows)} rows)")


def main() -> None:
    subs = rd(DATA / "substances.csv")
    name = {s["ids_code"]: s["incb_name"] for s in subs}
    group = {s["ids_code"]: s["group"] for s in subs}
    scores = {frozenset((r["ids_a"], r["ids_b"])): r for r in rd(TAB / "pair_scores.csv")}

    # ---------------- A. 정신질환 ----------------
    psych_of: dict[str, set] = defaultdict(set)
    label_of: dict[str, str] = {}
    for d in rd(DATA / "db_ctd_diseases.csv"):
        cats = set((d["disease_categories"] or "").split("|"))
        if not (cats & PSYCH_CATEGORIES):
            continue
        if d["evidence_kind"] != "direct":       # 직접 근거만 쓴다
            continue
        psych_of[d["ids_code"]].add(d["disease_id"])
        label_of[d["disease_id"]] = d["disease_name"]

    trials_psych: dict[str, int] = defaultdict(int)
    for t in rd(DATA / "db_clinicaltrials_conditions.csv"):
        if t["is_psychiatric_or_neuro"] == "yes":
            trials_psych[t["ids_code"]] += int(t["n_studies"])

    rows = []
    for a, b in combinations(sorted(psych_of), 2):
        sh = psych_of[a] & psych_of[b]
        if not sh:
            continue
        sc = scores.get(frozenset((a, b)))
        rows.append({
            "ids_a": a, "name_a": name.get(a, a), "group_a": group.get(a, ""),
            "ids_b": b, "name_b": name.get(b, b), "group_b": group.get(b, ""),
            "n_shared_psychiatric_diseases": len(sh),
            "n_psych_a": len(psych_of[a]), "n_psych_b": len(psych_of[b]),
            "jaccard": round(len(sh) / len(psych_of[a] | psych_of[b]), 4),
            "shared_idf_main": sc["shared_idf"] if sc else "",
            "rank_main": sc["rank"] if sc else "",
            "ct_gov_psych_studies_a": trials_psych.get(a, 0),
            "ct_gov_psych_studies_b": trials_psych.get(b, 0),
            "example_shared_diseases": "; ".join(label_of[d] for d in sorted(sh)[:4]),
            "db": "CTD (direct evidence) + ClinicalTrials.gov",
        })
    rows.sort(key=lambda r: -r["n_shared_psychiatric_diseases"])
    wr(TAB / "extra_psychiatric.csv", rows)
    if rows:
        print(f"    {len(psych_of)} substances carry psychiatric disease nodes; "
              f"top pair shares {rows[0]['n_shared_psychiatric_diseases']}")

    # ---------------- B. 개인차 (약물유전체) ----------------
    pg = rd(DATA / "db_clinpgx_pairs.csv")
    genes_of: dict[str, dict[str, str]] = defaultdict(dict)   # ids -> gene -> level
    for r in pg:
        cur = genes_of[r["ids_code"]].get(r["gene_symbol"], "Z")
        genes_of[r["ids_code"]][r["gene_symbol"]] = min(cur, r["cpic_level"] or "Z")

    # 대사효소만 추린다. 표적 유전자(OPRM1 등)는 노출 차이를 설명하지 않는다.
    METABOLIC = {"CYP2D6", "CYP2B6", "CYP2C19", "CYP3A5", "CYP3A4", "UGT2B15", "ABCB1"}
    rows2 = []
    for a, b in combinations(sorted(genes_of), 2):
        sh = set(genes_of[a]) & set(genes_of[b])
        shm = sh & METABOLIC
        if not sh:
            continue
        sc = scores.get(frozenset((a, b)))
        best = min((genes_of[a][g] for g in sh), default="")
        rows2.append({
            "ids_a": a, "name_a": name.get(a, a), "group_a": group.get(a, ""),
            "ids_b": b, "name_b": name.get(b, b), "group_b": group.get(b, ""),
            "shared_pharmacogenes": "; ".join(sorted(sh)),
            "shared_metabolic_enzymes": "; ".join(sorted(shm)),
            "n_shared_metabolic": len(shm),
            "best_cpic_level": best,
            "strong_evidence": "yes" if best and best[0] in "AB" else "no",
            "genotype_dependent_pair": "yes" if shm and best and best[0] in "AB" else "no",
            "shared_idf_main": sc["shared_idf"] if sc else "",
            "rank_main": sc["rank"] if sc else "",
            "db": "ClinPGx / CPIC",
        })
    rows2.sort(key=lambda r: (-r["n_shared_metabolic"], r["best_cpic_level"]))
    wr(TAB / "extra_pharmacogenomic.csv", rows2)
    if rows2:
        gd = [r for r in rows2 if r["genotype_dependent_pair"] == "yes"]
        print(f"    {len(gd)} pairs share a polymorphic metabolic enzyme with CPIC level A/B")


if __name__ == "__main__":
    main()
