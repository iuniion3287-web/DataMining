"""CTD 한 곳에 얼마나 기대고 있는가.

왜 필요한가
  노드 2,272개 중 1,723개(76%)가 CTD 에서 나온다. "DB 12곳을 썼다"고 적어 놓고
  실제로는 한 DB 가 결과를 떠받치고 있다면, 그 사실을 숫자로 밝혀야 한다.
  CTD 는 문헌 동시언급 기반이라 **많이 연구된 물질일수록 유전자가 많이 붙는** 편향도
  의심된다. 그 편향도 측정한다.

무엇을 재는가
  1. 노드 수가 아니라 **점수 기여분**으로 본 CTD 비중.
     CTD 노드의 대부분은 한 물질에만 붙어 공통 노드가 되지 못한다. 노드 수 76% 가
     그대로 영향력 76% 를 뜻하지 않는다.
  2. 세 가지 노드 집합(전체 / CTD 제외 / CTD 만)으로 점수를 다시 매겨,
     **핵심 결론이 어디서 오는가**를 본다. 보는 값은 상위 조합, 순위 상관,
     그리고 FAERS 신호와의 상관(주 결과)이다.
  3. 문헌 편향 점검: 물질의 CTD 유전자 수가 그 물질의 FAERS 보고 수와 같이 움직이는가.
     같이 움직인다면 CTD 노드 수는 생물학이 아니라 '얼마나 많이 쓰이고 연구되었는가'를
     재고 있을 수 있다.

출력
  experiment/tables/ctd_dependence.csv       세 노드 집합의 결과 비교
  experiment/tables/ctd_score_share.csv      쌍마다 CTD 가 차지하는 점수 비중
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "experiment" / "tables"
DATA = ROOT / "data"


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(p: Path, rows: list[dict]) -> None:
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote experiment/tables/{p.name} ({len(rows)} rows)")


# e02 와 같은 식을 쓴다. 비교가 성립하려면 점수 계산이 똑같아야 한다.
def build(rows: list[dict], types: set[str]) -> dict[str, dict]:
    out: dict[str, dict] = defaultdict(dict)
    for r in rows:
        if r["node_type"] not in types:
            continue
        k = (r["node_type"], r["node_id"])
        out[r["ids_code"]][k] = max(out[r["ids_code"]].get(k, 0.0), float(r["weight"]))
    return out


def idf_of(sets: dict[str, dict]) -> dict:
    M = len(sets)
    df: dict = defaultdict(int)
    for nodes in sets.values():
        for k in nodes:
            df[k] += 1
    return {k: math.log(M / v) for k, v in df.items()}


def score_all(sets: dict[str, dict], idf: dict) -> dict[frozenset, float]:
    out = {}
    for a, b in combinations(sorted(sets), 2):
        na, nb = sets[a], sets[b]
        if len(na) > len(nb):
            na, nb = nb, na
        out[frozenset((a, b))] = sum(idf[k] * min(sets[a][k], sets[b][k])
                                     for k in na if k in nb)
    return out


def auc(scores: list[float], labels: list[int]) -> float:
    pos = [s for s, l in zip(scores, labels) if l == 1]
    neg = [s for s, l in zip(scores, labels) if l == 0]
    if not pos or not neg:
        return float("nan")
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def main() -> None:
    nodes = rd(TAB / "nodes_long.csv")
    inter = rd(TAB / "faers_interaction.csv")
    all_types = {r["node_type"] for r in nodes}

    # ---------------------------------------------- 1. 노드 수 vs 점수 기여분
    print("1) 노드 수로 본 비중과 점수로 본 비중은 다르다")
    sets_all = build(nodes, all_types)
    idf_all = idf_of(sets_all)
    df_cnt: dict = defaultdict(int)
    for s in sets_all.values():
        for k in s:
            df_cnt[k] += 1

    n_nodes = defaultdict(int)
    n_shareable = defaultdict(int)
    for k, d in df_cnt.items():
        n_nodes[k[0]] += 1
        if d >= 2:
            n_shareable[k[0]] += 1

    share_rows = []
    contrib = defaultdict(float)
    total = 0.0
    for a, b in combinations(sorted(sets_all), 2):
        na, nb = sets_all[a], sets_all[b]
        small = na if len(na) <= len(nb) else nb
        per = defaultdict(float)
        for k in small:
            if k in (nb if small is na else na):
                per[k[0]] += idf_all[k] * min(sets_all[a][k], sets_all[b][k])
        s = sum(per.values())
        total += s
        for t, v in per.items():
            contrib[t] += v
        if s > 0:
            share_rows.append({"ids_a": a, "ids_b": b,
                               "shared_idf": round(s, 4),
                               "ctd_share_of_score": round(per.get("CTD_GENE", 0.0) / s, 4)})

    tot_nodes = sum(n_nodes.values())
    tot_share = sum(n_shareable.values())
    print(f"    {'노드종류':11} {'고유노드':>8} {'비중':>6} {'공통가능':>8} {'비중':>6} "
          f"{'점수기여':>10} {'비중':>6}")
    for t in sorted(n_nodes, key=lambda x: -n_nodes[x]):
        print(f"    {t:11} {n_nodes[t]:8} {100*n_nodes[t]/tot_nodes:5.1f}% "
              f"{n_shareable[t]:8} {100*n_shareable[t]/tot_share:5.1f}% "
              f"{contrib[t]:10.1f} {100*contrib[t]/total:5.1f}%")

    share_rows.sort(key=lambda r: -r["ctd_share_of_score"])
    write(TAB / "ctd_score_share.csv", share_rows)
    vals = sorted(r["ctd_share_of_score"] for r in share_rows)
    med = vals[len(vals) // 2]
    print(f"    쌍마다 CTD 가 차지하는 점수 비중: 중앙값 {med:.3f}, "
          f"0.5 초과 쌍 {sum(1 for v in vals if v > 0.5)}/{len(vals)}")

    # ------------------------------------- 2. 노드 집합 셋으로 핵심 결론 재계산
    print("\n2) 노드 집합을 바꿔 핵심 결론이 어디서 오는지 본다")
    clean = [r for r in inter
             if r.get("pair_has_antiseizure_drug") == "no"
             and r.get("interaction_type") in
             ("synergy", "antagonism", "additive / not distinguishable")]
    base_rank = {frozenset((r["ids_a"], r["ids_b"])): float(r["shared_idf"]) for r in clean}

    variants = {
        "all node types": all_types,
        "without CTD": all_types - {"CTD_GENE"},
        "CTD only": {"CTD_GENE"},
    }
    out_rows = []
    top20_ref = None
    for label, types in variants.items():
        sets = build(nodes, types)
        if len(sets) < 2:
            continue
        idf = idf_of(sets)
        sc = score_all(sets, idf)
        pairs_sc, om, lab = [], [], []
        for r in clean:
            k = frozenset((r["ids_a"], r["ids_b"]))
            if k not in sc:
                continue
            pairs_sc.append(sc[k])
            om.append(float(r["omega"]))
            lab.append(1 if r["interaction_type"] == "synergy" else 0)
        rho, p = spearmanr(pairs_sc, om)
        ranked = sorted(sc, key=lambda k: -sc[k])
        top20 = ranked[:20]
        if top20_ref is None:
            top20_ref = set(top20)
        # 전체 순위와의 상관 (공통 쌍만)
        common = [k for k in sc if k in base_rank]
        rho_rank, _ = spearmanr([sc[k] for k in common], [base_rank[k] for k in common])
        top_pair = ranked[0]
        names = {r["ids_a"]: r["name_a"] for r in inter} | {r["ids_b"]: r["name_b"] for r in inter}
        out_rows.append({
            "node_set": label,
            "n_node_types": len(types),
            "spearman_rho_vs_omega": round(float(rho), 4), "p_vs_omega": f"{p:.3g}",
            "auc_synergy": round(auc(pairs_sc, lab), 4) if sum(lab) else "",
            "spearman_rho_vs_full_ranking": round(float(rho_rank), 4),
            "top20_shared_with_full": len(set(top20) & top20_ref),
            "top_pair": " + ".join(sorted(names.get(x, x) for x in top_pair)),
        })
        print(f"    {label:16} rho(Omega)={rho:+.4f} (p={p:.3g})  "
              f"AUC={out_rows[-1]['auc_synergy']}  "
              f"rho(전체순위)={rho_rank:.4f}  top20 공통 {out_rows[-1]['top20_shared_with_full']}/20")
        print(f"                     1위: {out_rows[-1]['top_pair']}")
    write(TAB / "ctd_dependence.csv", out_rows)

    # ------------------------------------------------------ 3. 문헌 편향 점검
    print("\n3) CTD 유전자 수가 '얼마나 많이 보고된 약인가'를 따라가는가")
    single = rd(DATA / "db_faers_single.csv")
    rep = {}
    for r in single:
        try:
            rep[r["ids_code"]] = int(r.get("n_reports_with_drug") or 0)
        except ValueError:
            continue
    ctd_n = defaultdict(int)
    for r in nodes:
        if r["node_type"] == "CTD_GENE":
            ctd_n[r["ids_code"]] += 1
    both = [(ctd_n.get(i, 0), rep[i]) for i in rep if rep[i] > 0]
    if len(both) > 5:
        rho, p = spearmanr([x for x, _ in both], [y for _, y in both])
        print(f"    물질 {len(both)}종에서 CTD 유전자 수 vs FAERS 보고 수: "
              f"rho={rho:+.3f} (p={p:.3g})")
        print("    양의 상관이면 CTD 노드 수는 생물학이 아니라 '연구·사용량'을 반영할 수 있다.")
        out_rows.append({"node_set": "literature-bias check (CTD gene count vs FAERS reports)",
                         "n_node_types": len(both),
                         "spearman_rho_vs_omega": round(float(rho), 4),
                         "p_vs_omega": f"{p:.3g}", "auc_synergy": "",
                         "spearman_rho_vs_full_ranking": "", "top20_shared_with_full": "",
                         "top_pair": ""})
        write(TAB / "ctd_dependence.csv", out_rows)
    else:
        print("    FAERS 단독 보고 수를 읽지 못해 건너뛴다.")


if __name__ == "__main__":
    main()
