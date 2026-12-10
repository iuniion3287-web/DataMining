"""물질 쌍마다 공통 노드 점수를 매긴다. (보고서 필수 3번의 근거)

기본 판단 규칙 (수업 규칙)
  "네트워크에서 공통 노드에 많이 연결되는 물질 조합일수록 상호작용이 높다고 본다."

이 파일은 그 규칙을 두 가지로 계산한다.

  shared_count   공통 노드의 개수. 수업에서 쓴 기본 지표.
  shared_idf     공통 노드에 희소성 가중을 준 점수.

왜 가중이 필요한가
  CYP3A4 처럼 거의 모든 물질에 붙는 노드와 GABRA1 처럼 일부 물질에만 붙는 노드를
  같은 1점으로 세면, 흔한 노드가 점수를 지배해 쌍이 서로 구분되지 않는다.
  문서 검색에서 쓰는 역문서빈도(IDF)를 그대로 가져온다.

      idf(n) = ln( M / df(n) )      M = 노드를 하나 이상 가진 물질 수
                                    df(n) = 노드 n 을 가진 물질 수

  모든 물질이 가진 노드는 idf=0 이 되어 점수에 기여하지 않는다.

  shared_idf(A,B) = sum over n in N(A) ∩ N(B) of  idf(n) * min(w_A(n), w_B(n))
      w 는 link_type 가중치(observed 1.0, inferred 0.5).

FAERS 자료는 이 파일에서 전혀 쓰지 않는다. 검증을 독립적으로 하기 위해서다.

출력
  experiment/tables/pair_scores.csv     모든 쌍의 점수와 노드 종류별 분해
  experiment/tables/tie_analysis.csv    DB를 늘릴수록 동점이 줄어드는가
  experiment/tables/permutation_test.csv 무작위 재배치 대비 상위 점수의 유의성
  experiment/tables/node_idf.csv        노드별 df 와 idf (흔한 노드 확인용)
"""
from __future__ import annotations

import csv
import math
import random
from collections import defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "experiment" / "tables"

# 노드 종류를 어느 DB가 준 것으로 볼지 — 동점 분석에서 DB를 하나씩 더하는 순서
DB_ORDER = [
    ("AOP-Wiki only",      {"AOP_EVENT"}),
    ("+ ChEMBL/UniProt",   {"AOP_EVENT", "TARGET"}),
    ("+ CTD",              {"AOP_EVENT", "TARGET", "CTD_GENE"}),
    ("+ Reactome",         {"AOP_EVENT", "TARGET", "CTD_GENE", "PATHWAY"}),
    ("+ STRING",           {"AOP_EVENT", "TARGET", "CTD_GENE", "PATHWAY", "STRING_NB"}),
    ("+ ClinPGx",          {"AOP_EVENT", "TARGET", "CTD_GENE", "PATHWAY", "STRING_NB", "PHARMGENE"}),
]
ALL_TYPES = DB_ORDER[-1][1]


def load() -> list[dict]:
    with open(TAB / "nodes_long.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def build(rows: list[dict], types: set[str]) -> dict[str, dict[tuple[str, str], float]]:
    """물질 -> {(node_type, node_id): weight}"""
    out: dict[str, dict[tuple[str, str], float]] = defaultdict(dict)
    for r in rows:
        if r["node_type"] not in types:
            continue
        k = (r["node_type"], r["node_id"])
        w = float(r["weight"])
        out[r["ids_code"]][k] = max(out[r["ids_code"]].get(k, 0.0), w)
    return out


def idf_of(sets: dict[str, dict]) -> tuple[dict[tuple[str, str], float], dict]:
    M = len(sets)
    df: dict[tuple[str, str], int] = defaultdict(int)
    for nodes in sets.values():
        for k in nodes:
            df[k] += 1
    return {k: math.log(M / v) for k, v in df.items()}, df


def score_pairs(sets, idf) -> list[dict]:
    out = []
    ids = sorted(sets)
    for a, b in combinations(ids, 2):
        na, nb = sets[a], sets[b]
        if len(na) > len(nb):
            na, nb = nb, na
        shared = [k for k in na if k in nb]
        s = sum(idf[k] * min(sets[a][k], sets[b][k]) for k in shared)
        bytype = defaultdict(int)
        for t, _ in shared:
            bytype[t] += 1
        out.append({"ids_a": a, "ids_b": b, "shared_count": len(shared),
                    "shared_idf": s, "_shared": shared, "_bytype": dict(bytype)})
    return out


def main() -> None:
    rows = load()
    names = {r["ids_code"]: r["incb_name"] for r in rows}
    groups = {r["ids_code"]: r["group"] for r in rows}

    # ---------- 전체 DB 기준 점수 ----------
    sets = build(rows, ALL_TYPES)
    idf, df = idf_of(sets)
    pairs = score_pairs(sets, idf)

    with open(TAB / "node_idf.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["node_type", "node_id", "df_substances", "idf", "share_of_substances"])
        for (t, n), d in sorted(df.items(), key=lambda x: -x[1]):
            w.writerow([t, n, d, round(idf[(t, n)], 4), round(d / len(sets), 3)])
    print(f"  wrote node_idf.csv ({len(df)} nodes, {len(sets)} substances)")

    rank = sorted(pairs, key=lambda r: -r["shared_idf"])
    with open(TAB / "pair_scores.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rank", "ids_a", "name_a", "group_a", "ids_b", "name_b", "group_b",
                    "group_pair", "shared_count", "shared_idf",
                    "n_TARGET", "n_CTD_GENE", "n_PATHWAY", "n_STRING_NB",
                    "n_AOP_EVENT", "n_PHARMGENE", "top_shared_nodes"])
        for i, r in enumerate(rank, 1):
            bt = r["_bytype"]
            top = sorted(r["_shared"], key=lambda k: -idf[k])[:6]
            gp = "-".join(sorted([groups[r["ids_a"]], groups[r["ids_b"]]]))
            w.writerow([i, r["ids_a"], names[r["ids_a"]], groups[r["ids_a"]],
                        r["ids_b"], names[r["ids_b"]], groups[r["ids_b"]], gp,
                        r["shared_count"], round(r["shared_idf"], 4),
                        bt.get("TARGET", 0), bt.get("CTD_GENE", 0), bt.get("PATHWAY", 0),
                        bt.get("STRING_NB", 0), bt.get("AOP_EVENT", 0), bt.get("PHARMGENE", 0),
                        "; ".join(f"{t}:{n}" for t, n in top)])
    print(f"  wrote pair_scores.csv ({len(rank)} pairs)")
    print("  top 10 by shared_idf:")
    for r in rank[:10]:
        print(f"    {names[r['ids_a']]:22} + {names[r['ids_b']]:22} "
              f"count={r['shared_count']:4} idf={r['shared_idf']:8.2f}")

    # ---------- 동점 분석: DB를 늘릴수록 쌍이 구분되는가 ----------
    tie_rows = []
    for label, types in DB_ORDER:
        s2 = build(rows, types)
        if len(s2) < 2:
            continue
        i2, _ = idf_of(s2)
        p2 = score_pairs(s2, i2)
        n = len(p2)

        def tie_rate(vals):
            """같은 값을 가진 다른 쌍이 하나라도 있으면 그 쌍은 '구분 안 됨'."""
            if not vals:
                return 0.0
            c = defaultdict(int)
            for v in vals:
                c[v] += 1
            return sum(k for k in c.values() if k > 1) / len(vals)

        # 공통 노드가 아예 없는 쌍은 모두 0점이라 항상 동점이다.
        # 이들을 따로 세고, 동점률은 '공통 노드가 하나라도 있는 쌍' 안에서도 계산한다.
        linked = [p for p in p2 if p["shared_count"] > 0]
        cvals = [p["shared_count"] for p in p2]
        ivals = [round(p["shared_idf"], 6) for p in p2]
        cl = [p["shared_count"] for p in linked]
        il = [round(p["shared_idf"], 6) for p in linked]
        tie_rows.append({
            "db_set": label, "substances": len(s2), "pairs": n,
            "pairs_with_no_shared_node": n - len(linked),
            "pairs_linked": len(linked),
            "distinct_count_values": len(set(cvals)),
            "tie_rate_count": round(tie_rate(cvals), 4),
            "distinct_idf_values": len(set(ivals)),
            "tie_rate_idf": round(tie_rate(ivals), 4),
            "tie_rate_count_linked_only": round(tie_rate(cl), 4),
            "tie_rate_idf_linked_only": round(tie_rate(il), 4),
        })
        t = tie_rows[-1]
        print(f"    {label:20} pairs={n:5} linked={len(linked):5} "
              f"tie(count)={t['tie_rate_count_linked_only']:.3f} "
              f"tie(idf)={t['tie_rate_idf_linked_only']:.3f}  [linked only]")
    with open(TAB / "tie_analysis.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(tie_rows[0].keys()))
        w.writeheader()
        w.writerows(tie_rows)

    # ---------- 순열 검정 ----------
    # 귀무모형: 이중 간선 교환(configuration model)으로, 다음 세 가지를 **모두 유지**한 채
    # 어느 물질이 어느 노드에 붙는지만 뒤섞는다.
    #   (1) 노드가 붙은 물질 수 df  -> IDF 가 그대로 유지된다
    #   (2) 물질이 가진 노드 수
    #   (3) 물질별 '노드 종류' 구성 (교환을 같은 node_type 안에서만 한다)
    #
    # (3)이 없으면 귀무모형이 비현실적으로 커진다. 노드의 75%가 한 물질에만 붙는
    # 고유 노드이고 물질마다 종류 구성이 크게 다르기 때문이다(예: phenobarbital 은
    # CTD 유전자가 1,225개). 종류를 섞으면 CTD 고유 유전자가 df 가 높은 STRING
    # 이웃으로 바뀌어 무작위 겹침이 폭증한다.
    # 처음에는 (1)도 없이 전체 노드 풀에서 다시 뽑았고 p=1.0 이 나왔다.
    # 두 실수 모두 experiment/attempt_log.md 에 적었다.
    rng = random.Random(20261209)
    edges_by_type: dict[str, list] = defaultdict(list)
    for s, nodes in sets.items():
        for k in nodes:
            edges_by_type[k[0]].append((s, k))
    obs_top = rank[0]["shared_idf"]
    obs_mean_top20 = sum(r["shared_idf"] for r in rank[:20]) / 20
    N_PERM, SWAP_FACTOR = 100, 5
    null_top, null_mean = [], []
    # 쌍마다 자기 자신의 귀무분포를 모은다. 전체 최대값은 물질의 노드 수에 끌려다니므로
    # 쌍별 비교가 더 올바른 검정이다.
    null_pair: dict[tuple[str, str], list[float]] = defaultdict(list)

    for _ in range(N_PERM):
        shuf: dict[str, dict] = defaultdict(dict)
        for ntype, elist in edges_by_type.items():
            e = list(elist)
            cur = set(e)
            for _ in range(SWAP_FACTOR * len(e)):
                i, j = rng.randrange(len(e)), rng.randrange(len(e))
                (s1, n1), (s2, n2) = e[i], e[j]
                if s1 == s2 or n1 == n2:
                    continue
                if (s1, n2) in cur or (s2, n1) in cur:
                    continue
                cur.discard((s1, n1)); cur.discard((s2, n2))
                cur.add((s1, n2)); cur.add((s2, n1))
                e[i], e[j] = (s1, n2), (s2, n1)
            for s, k in e:
                shuf[s][k] = sets[s].get(k, 1.0)
        p = score_pairs(shuf, idf)
        for r in p:
            null_pair[(r["ids_a"], r["ids_b"])].append(r["shared_idf"])
        p.sort(key=lambda r: -r["shared_idf"])
        null_top.append(p[0]["shared_idf"])
        null_mean.append(sum(r["shared_idf"] for r in p[:20]) / 20)

    def pval(null, obs):
        return (sum(1 for v in null if v >= obs) + 1) / (len(null) + 1)

    with open(TAB / "permutation_test.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["statistic", "observed", "null_mean", "null_sd", "null_max",
                    "n_permutations", "null_model", "p_value"])
        for lab, null, obs in (("max shared_idf", null_top, obs_top),
                               ("mean shared_idf of top 20 pairs", null_mean, obs_mean_top20)):
            mu = sum(null) / len(null)
            sd = (sum((v - mu) ** 2 for v in null) / max(1, len(null) - 1)) ** 0.5
            w.writerow([lab, round(obs, 4), round(mu, 4), round(sd, 4), round(max(null), 4),
                        len(null),
                        "double-edge swap within node type (preserves df, substance degree, type mix)",
                        round(pval(null, obs), 4)])
    mu = sum(null_top) / len(null_top)
    print(f"  permutation test ({N_PERM} type-stratified degree-preserving swaps):")
    print(f"    max shared_idf    observed={obs_top:.2f}  null mean={mu:.2f}  "
          f"p={pval(null_top, obs_top):.4f}   (size-driven; see note)")
    mu2 = sum(null_mean) / len(null_mean)
    print(f"    mean of top 20    observed={obs_mean_top20:.2f}  null mean={mu2:.2f}  "
          f"p={pval(null_mean, obs_mean_top20):.4f}")

    # ---------- 쌍별 유의성 ----------
    # 순열 100회로는 경험적 p 의 최솟값이 1/101 = 0.0099 다. 쌍이 861개이므로
    # BH 보정 후에는 어떤 쌍도 q<0.05 에 도달할 수 없다(실제로 0/861 이 나왔다).
    # 그래서 쌍마다 귀무분포의 평균과 표준편차로 z 점수를 내고 정규근사로 p 를 구한다.
    # 경험적 p 도 함께 남겨 둔다. 정규근사를 쓴다는 사실은 보고서에 적는다.
    from statistics import mean, pstdev
    from math import erfc, sqrt

    per = []
    for r in rank:
        null = null_pair.get((r["ids_a"], r["ids_b"]), [])
        mu_p = mean(null) if null else 0.0
        sd_p = pstdev(null) if len(null) > 1 else 0.0
        z = (r["shared_idf"] - mu_p) / sd_p if sd_p > 0 else 0.0
        p_norm = 0.5 * erfc(z / sqrt(2))          # 단측 (관측 >= 귀무)
        per.append({"ids_a": r["ids_a"], "ids_b": r["ids_b"],
                    "observed": r["shared_idf"], "null_mean": mu_p, "null_sd": sd_p,
                    "z": z,
                    "enrichment": (r["shared_idf"] / mu_p) if mu_p > 0 else "",
                    "p_empirical": pval(null, r["shared_idf"]) if null else 1.0,
                    "p": p_norm})
    per.sort(key=lambda d: d["p"])
    m = len(per)
    prev = 1.0
    for i in range(m - 1, -1, -1):
        q = min(prev, per[i]["p"] * m / (i + 1))
        per[i]["q"] = prev = q
    qmap = {(d["ids_a"], d["ids_b"]): d for d in per}

    with open(TAB / "pair_permutation.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rank", "ids_a", "name_a", "ids_b", "name_b", "observed_shared_idf",
                    "null_mean", "null_sd", "z_score", "enrichment_vs_null",
                    "p_normal_approx", "p_empirical", "q_value_BH"])
        for i, r in enumerate(rank, 1):
            d = qmap[(r["ids_a"], r["ids_b"])]
            w.writerow([i, r["ids_a"], names[r["ids_a"]], r["ids_b"], names[r["ids_b"]],
                        round(r["shared_idf"], 4), round(d["null_mean"], 4),
                        round(d["null_sd"], 4), round(d["z"], 3),
                        round(d["enrichment"], 3) if d["enrichment"] != "" else "",
                        f"{d['p']:.3g}", round(d["p_empirical"], 4), f"{d['q']:.3g}"])
    sig = sum(1 for d in per if d["q"] < 0.05)
    print(f"  wrote pair_permutation.csv — {sig}/{m} pairs share more than their own null "
          f"(BH q<0.05)")
    print("    strongest enrichment over the null (q<0.05):")
    for d in sorted((d for d in per if d["q"] < 0.05),
                    key=lambda d: -d["z"])[:6]:
        print(f"      {names[d['ids_a']]:20} + {names[d['ids_b']]:20} "
              f"obs={d['observed']:7.2f} null={d['null_mean']:6.2f} "
              f"z={d['z']:6.2f} q={d['q']:.3g}")


if __name__ == "__main__":
    main()
