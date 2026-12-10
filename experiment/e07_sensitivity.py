"""반례 점검: 약한 연결을 빼면 상위 조합이 바뀌는가.

수업 규칙: "약한 연결을 지우면 후보 선정이 바뀌는지 확인한다."

세 가지를 본다.
  1) 노드 종류를 하나씩 빼고 전체 순위가 얼마나 흔들리는가 (Spearman)
  2) 상위 20쌍이 얼마나 유지되는가 (겹침 수)
  3) 분석자가 제안한 연결(inferred)만 모두 빼면 어떻게 되는가

출력
  experiment/tables/sensitivity.csv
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

ALL_TYPES = ["TARGET", "CTD_GENE", "PATHWAY", "STRING_NB", "AOP_EVENT", "PHARMGENE"]
TOP_N = 20


def load() -> list[dict]:
    with open(TAB / "nodes_long.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def score(rows: list[dict], keep_types: set[str], keep_inferred: bool = True):
    sets: dict[str, dict] = defaultdict(dict)
    for r in rows:
        if r["node_type"] not in keep_types:
            continue
        if not keep_inferred and r["link_type"] == "inferred":
            continue
        k = (r["node_type"], r["node_id"])
        sets[r["ids_code"]][k] = max(sets[r["ids_code"]].get(k, 0.0), float(r["weight"]))
    if len(sets) < 2:
        return {}, sets
    M = len(sets)
    df: dict = defaultdict(int)
    for nodes in sets.values():
        for k in nodes:
            df[k] += 1
    idf = {k: math.log(M / v) for k, v in df.items()}
    out = {}
    for a, b in combinations(sorted(sets), 2):
        na, nb = sets[a], sets[b]
        if len(na) > len(nb):
            na, nb = nb, na
        s = sum(idf[k] * min(sets[a][k], sets[b][k]) for k in na if k in nb)
        out[(a, b)] = s
    return out, sets


def compare(base: dict, alt: dict, label: str, note: str) -> dict:
    common = sorted(set(base) & set(alt))
    if len(common) < 5:
        return {"variant": label, "what_changed": note, "pairs_compared": len(common),
                "spearman_rho": "", "top20_retained": "", "new_top_pair": ""}
    rho, _ = spearmanr([base[k] for k in common], [alt[k] for k in common])
    top_b = [k for k, _ in sorted(base.items(), key=lambda x: -x[1])[:TOP_N]]
    top_a = [k for k, _ in sorted(alt.items(), key=lambda x: -x[1])[:TOP_N]]
    new_top = max(alt, key=alt.get)
    return {"variant": label, "what_changed": note, "pairs_compared": len(common),
            "spearman_rho": round(float(rho), 4),
            "top20_retained": f"{len(set(top_b) & set(top_a))}/{TOP_N}",
            "new_top_pair": f"{new_top[0]} + {new_top[1]}"}


def main() -> None:
    rows = load()
    names = {r["ids_code"]: r["incb_name"] for r in rows}
    base, _ = score(rows, set(ALL_TYPES))
    base_top = max(base, key=base.get)
    print(f"  baseline: {len(base)} pairs, top = "
          f"{names[base_top[0]]} + {names[base_top[1]]} ({base[base_top]:.2f})")

    out = [{"variant": "full model", "what_changed": "all six node types, observed + inferred",
            "pairs_compared": len(base), "spearman_rho": 1.0,
            "top20_retained": f"{TOP_N}/{TOP_N}",
            "new_top_pair": f"{names[base_top[0]]} + {names[base_top[1]]}"}]

    for t in ALL_TYPES:
        keep = set(ALL_TYPES) - {t}
        alt, _ = score(rows, keep)
        r = compare(base, alt, f"without {t}", f"node type {t} removed")
        if r["new_top_pair"] and " + " in r["new_top_pair"]:
            a, b = r["new_top_pair"].split(" + ")
            r["new_top_pair"] = f"{names.get(a, a)} + {names.get(b, b)}"
        out.append(r)
        print(f"    {r['variant']:22} rho={r['spearman_rho']!s:>7}  "
              f"top20 kept {r['top20_retained']}  new top: {r['new_top_pair']}")

    alt, _ = score(rows, set(ALL_TYPES), keep_inferred=False)
    r = compare(base, alt, "observed links only",
                "all analyst-proposed links removed (STRING neighbours, AOP event mapping)")
    if " + " in str(r["new_top_pair"]):
        a, b = r["new_top_pair"].split(" + ")
        r["new_top_pair"] = f"{names.get(a, a)} + {names.get(b, b)}"
    out.append(r)
    print(f"    {r['variant']:22} rho={r['spearman_rho']!s:>7}  "
          f"top20 kept {r['top20_retained']}  new top: {r['new_top_pair']}")

    with open(TAB / "sensitivity.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"  wrote sensitivity.csv ({len(out)} variants)")


if __name__ == "__main__":
    main()
