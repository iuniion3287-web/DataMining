"""FAERS 자료로 공통 노드 점수를 검증하고, 상호작용 유형을 분류한다.

이 파일이 이 프로젝트의 핵심 주장이다.

  1단계  분자 수준 DB(PubChem~ClinPGx)로만 매긴 shared_idf 점수  <- e02, FAERS 미사용
  2단계  FAERS(실제 사람의 자발 보고)를 꺼내 쌍마다 상호작용 신호를 계산
  3단계  "1단계 점수가 높은 쌍이 2단계에서도 신호가 큰가"를 상관으로 측정

FAERS는 1단계에서 한 번도 쓰이지 않으므로 held-out 자료다.

상호작용 신호: Omega shrinkage
  Noren GN, Sundberg R, Bate A, Edwards IR. A statistical methodology for
  drug-drug interaction surveillance. Statistics in Medicine 2008;27:3057-3070.

  두 약물과 한 이상반응의 2x2x2 표에서, '상호작용이 없다'고 가정할 때의
  기대 보고 수를 단독 효과만으로 계산한다.

      E111 = (n11. * n1.1 * n.11) / (n1.. * n.1. * n..1) * n...

      n111 = A, B, 이상반응이 모두 있는 보고 수
      n11. = A, B 가 있는 보고 수          n1.. = A 가 있는 보고 수
      n1.1 = A, 이상반응이 있는 보고 수    n.1. = B 가 있는 보고 수
      n.11 = B, 이상반응이 있는 보고 수    n..1 = 이상반응이 있는 보고 수
      n... = 전체 보고 수

      Omega      = log2( (n111 + a) / (E111 + a) ),  a = 0.5
      Omega025   = Gamma(n111+a, 1) 사후분포의 2.5% 분위수로 만든 하한
      Omega975   = 97.5% 분위수로 만든 상한

유형 분류 (기준을 명시하고 쓴다)
      Omega025 > 0        -> synergy      기대보다 많이 보고됨
      Omega975 < 0        -> antagonism   기대보다 적게 보고됨
      구간이 0을 포함      -> additive/독립과 구분되지 않음

한계
  FAERS는 자발 보고다. 발생률이 아니고, 보고 편향과 적응증에 따른 교란이 있다.
  '함께 보고되었다'는 '함께 복용했다'를 보장하지 않는다. 보고서에 적는다.

출력
  experiment/tables/faers_interaction.csv   쌍별 Omega 와 유형
  experiment/tables/validation_summary.csv  상관계수, AUC, 표본 수
"""
from __future__ import annotations

import csv
import math
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.special import gammaincinv
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"

ALPHA = 0.5
# Omega 를 계산할 최소 보고 수. 너무 작으면 구간이 넓어 아무것도 말할 수 없다.
MIN_N111 = 3


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def omega(n111: int, e111: float) -> tuple[float, float, float]:
    """Omega 점추정과 95% 신용구간."""
    a = ALPHA
    point = math.log2((n111 + a) / (e111 + a))
    lo = math.log2(gammaincinv(n111 + a, 0.025) / (e111 + a))
    hi = math.log2(gammaincinv(n111 + a, 0.975) / (e111 + a))
    return point, lo, hi


def auc(scores: list[float], labels: list[int]) -> float:
    """순위 기반 AUC (Mann-Whitney U)."""
    pos = [s for s, l in zip(scores, labels) if l == 1]
    neg = [s for s, l in zip(scores, labels) if l == 0]
    if not pos or not neg:
        return float("nan")
    order = np.argsort(np.argsort(np.array(scores, dtype=float))) + 1
    rpos = sum(order[i] for i, l in enumerate(labels) if l == 1)
    n1, n0 = len(pos), len(neg)
    return (rpos - n1 * (n1 + 1) / 2) / (n1 * n0)


def main() -> None:
    totals = rd(DATA / "db_faers_totals.csv")[0]
    N = int(totals["n_reports_total"])
    n_event = int(totals["n_reports_with_seizure_event"])

    single = {r["faers_name"]: r for r in rd(DATA / "db_faers_single.csv")}
    cooc = rd(DATA / "db_faers_cooccur.csv")
    subs = rd(DATA / "substances.csv")
    faers_of_ids = {s["ids_code"]: s["faers_name"] for s in subs if s["faers_name"]}
    ids_of_faers = {v: k for k, v in faers_of_ids.items()}
    name_of_ids = {s["ids_code"]: s["incb_name"] for s in subs}

    scores = {}
    for r in rd(TAB / "pair_scores.csv"):
        scores[frozenset((r["ids_a"], r["ids_b"]))] = r

    out = []
    for c in cooc:
        a, b = c["drug_a"], c["drug_b"]
        ia, ib = ids_of_faers.get(a), ids_of_faers.get(b)
        if not ia or not ib:
            continue
        n11_ = int(c["n_ab"])
        n111 = int(c["n_ab_seizure"])
        n1__ = int(single[a]["n_reports_with_drug"])
        n_1_ = int(single[b]["n_reports_with_drug"])
        n1_1 = int(single[a]["n_reports_with_drug_and_seizure"])
        n_11 = int(single[b]["n_reports_with_drug_and_seizure"])
        if min(n1__, n_1_, n_event) == 0:
            continue
        e111 = (n11_ * n1_1 * n_11) / (n1__ * n_1_ * n_event) * N
        om, lo, hi = omega(n111, e111)
        if n111 < MIN_N111:
            kind, usable = "insufficient reports", "no"
        elif lo > 0:
            kind, usable = "synergy", "yes"
        elif hi < 0:
            kind, usable = "antagonism", "yes"
        else:
            kind, usable = "additive / not distinguishable", "yes"

        sc = scores.get(frozenset((ia, ib)))
        out.append({
            "ids_a": ia, "name_a": name_of_ids[ia], "faers_a": a,
            "ids_b": ib, "name_b": name_of_ids[ib], "faers_b": b,
            "group_pair": sc["group_pair"] if sc else "",
            "shared_count": sc["shared_count"] if sc else "",
            "shared_idf": sc["shared_idf"] if sc else "",
            "n_A": n1__, "n_B": n_1_, "n_AB": n11_,
            "n_A_event": n1_1, "n_B_event": n_11, "n_AB_event": n111,
            "expected_E111": round(e111, 3),
            "omega": round(om, 4), "omega_025": round(lo, 4), "omega_975": round(hi, 4),
            "interaction_type": kind, "usable": usable,
            "db": "openFDA FAERS", "retrieved": c.get("retrieved", ""),
        })

    out.sort(key=lambda r: -r["omega_025"])
    with open(TAB / "faers_interaction.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"  wrote faers_interaction.csv ({len(out)} pairs)")

    # ---------- 검증: 분자 점수가 실세계 신호를 예측하는가 ----------
    # 교란 보정: 항경련 적응증을 가진 약물은 '발작 환자에게 투여되기 때문에' 단독 발작
    # 보고율이 매우 높다(clobazam 30.6%, phenobarbital 19.4%, midazolam 10.3%).
    # 이는 약의 부작용이 아니라 적응증에 의한 교란(confounding by indication)이다.
    # 이런 약이 들어간 쌍을 뺀 부분집합에서도 같은 분석을 반복한다.
    anti = {r["ids_code"] for r in rd(DATA / "map_antiseizure_indication.csv")
            if r["antiseizure_indication"] == "yes"}
    for r in out:
        r["pair_has_antiseizure_drug"] = "yes" if (r["ids_a"] in anti or r["ids_b"] in anti) else "no"

    # 분류 결과를 다시 쓴다(열이 하나 늘었다)
    with open(TAB / "faers_interaction.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    def evaluate(subset: list[dict], label: str, note: str) -> dict:
        if len(subset) < 10:
            return {"analysis": label, "subset": note, "n_pairs": len(subset),
                    "spearman_rho_idf": "", "p_idf": "", "spearman_rho_count": "",
                    "p_count": "", "auc_idf": "", "auc_count": "",
                    "auc_idf_antagonism": "",
                    "n_synergy": "", "n_antagonism": ""}
        sidf = [float(r["shared_idf"]) for r in subset]
        scnt = [float(r["shared_count"]) for r in subset]
        om = [float(r["omega"]) for r in subset]
        lab = [1 if r["interaction_type"] == "synergy" else 0 for r in subset]
        # 상승작용만 재면 점수의 방향을 놓친다. Ω 의 기대값은 곱셈적 독립이므로
        # 같은 기전으로 듣는 두 약은 용량 가산으로 합쳐져 곱셈 척도에서 아래로 간다.
        # 공통 노드 점수가 재는 것이 기전 유사성이라면, 점수가 가려내는 쪽은
        # 상승작용이 아니라 길항이다. 두 방향을 모두 적어 비교할 수 있게 한다.
        lab_ant = [1 if r["interaction_type"] == "antagonism" else 0 for r in subset]
        r1, p1 = spearmanr(sidf, om)
        r2, p2 = spearmanr(scnt, om)
        d = {"analysis": label, "subset": note, "n_pairs": len(subset),
             "spearman_rho_idf": round(float(r1), 4), "p_idf": f"{p1:.3g}",
             "spearman_rho_count": round(float(r2), 4), "p_count": f"{p2:.3g}",
             "auc_idf": round(auc(sidf, lab), 4) if sum(lab) else "",
             "auc_count": round(auc(scnt, lab), 4) if sum(lab) else "",
             "auc_idf_antagonism": (round(auc(sidf, lab_ant), 4)
                                    if sum(lab_ant) else ""),
             "n_synergy": sum(lab),
             "n_antagonism": sum(1 for r in subset if r["interaction_type"] == "antagonism")}
        print(f"    {label:34} n={d['n_pairs']:4}  rho(idf)={d['spearman_rho_idf']:+.3f} "
              f"(p={d['p_idf']})  AUC syn={d['auc_idf']} ant={d['auc_idf_antagonism']}")
        return d

    use = [r for r in out if r["usable"] == "yes" and r["shared_idf"] != ""]
    clean = [r for r in use if r["pair_has_antiseizure_drug"] == "no"]
    rows = [
        evaluate(use, "all usable pairs", "every pair with >=3 co-reported seizure cases"),
        evaluate(clean, "excluding antiseizure drugs",
                 "pairs where neither substance has an approved antiseizure indication"),
    ]
    # 약리군별로도 본다. 같은 군 안에서는 작용 방향이 대체로 같다.
    from collections import Counter
    for gp in sorted({r["group_pair"] for r in use if r["group_pair"]}):
        sub = [r for r in clean if r["group_pair"] == gp]
        if len(sub) >= 10:
            rows.append(evaluate(sub, f"  within {gp}", "antiseizure drugs excluded"))

    with open(TAB / "validation_summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    counts = Counter(r["interaction_type"] for r in out)
    counts_clean = Counter(r["interaction_type"] for r in clean)
    print("  interaction types, all pairs       :", dict(counts))
    print("  interaction types, antiseizure out :", dict(counts_clean))

    # ---------- 기전 유사성 vs 기전 상보성 ----------
    # 공통 노드 점수가 높다는 것은 '같은 분자 기전을 쓴다'는 뜻이다.
    # Omega 의 기대값은 곱셈적 독립(Bliss 류)이므로, 같은 기전으로 작용하는 두 약은
    # 용량 가산(Loewe)으로 합쳐져 곱셈 척도에서는 기대보다 작게 보인다.
    # 그래서 '같은 군' 쌍이 길항으로 분류되는 비율이 높을 것이라고 예측하고 검정한다.
    from scipy.stats import fisher_exact
    gp_rows, mech_rows = [], []
    with_in = [r for r in clean if r["group_pair"] and
               r["group_pair"].split("-")[0] == r["group_pair"].split("-")[1]]
    cross = [r for r in clean if r["group_pair"] and
             r["group_pair"].split("-")[0] != r["group_pair"].split("-")[1]]

    for gp in sorted({r["group_pair"] for r in clean if r["group_pair"]}):
        sub = [r for r in clean if r["group_pair"] == gp]
        ns = sum(1 for r in sub if r["interaction_type"] == "synergy")
        na = sum(1 for r in sub if r["interaction_type"] == "antagonism")
        gp_rows.append({
            "group_pair": gp,
            "same_mechanism_class": "yes" if gp.split("-")[0] == gp.split("-")[1] else "no",
            "n_pairs": len(sub), "n_synergy": ns, "n_antagonism": na,
            "pct_synergy": round(100 * ns / len(sub), 1),
            "pct_antagonism": round(100 * na / len(sub), 1),
        })

    for kind in ("antagonism", "synergy"):
        a = sum(1 for r in with_in if r["interaction_type"] == kind)
        b = sum(1 for r in cross if r["interaction_type"] == kind)
        orr, p = fisher_exact([[a, len(with_in) - a], [b, len(cross) - b]])
        mech_rows.append({
            "outcome": kind,
            "same_mechanism_n": f"{a}/{len(with_in)}",
            "same_mechanism_pct": round(100 * a / len(with_in), 1) if with_in else "",
            "complementary_n": f"{b}/{len(cross)}",
            "complementary_pct": round(100 * b / len(cross), 1) if cross else "",
            "odds_ratio_same_vs_complementary": round(float(orr), 3),
            "fisher_p": f"{p:.4g}",
            "test": "Fisher exact, two-sided; antiseizure-indication pairs excluded",
        })
        print(f"    {kind:11} same-mechanism {a}/{len(with_in)} "
              f"({100*a/max(1,len(with_in)):.1f}%) vs complementary {b}/{len(cross)} "
              f"({100*b/max(1,len(cross)):.1f}%)  OR={orr:.2f} p={p:.4g}")

    with open(TAB / "mechanism_analysis.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(gp_rows[0].keys()))
        w.writeheader()
        w.writerows(gp_rows)
    with open(TAB / "mechanism_test.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(mech_rows[0].keys()))
        w.writeheader()
        w.writerows(mech_rows)
    print("  wrote mechanism_analysis.csv, mechanism_test.csv")


if __name__ == "__main__":
    main()
