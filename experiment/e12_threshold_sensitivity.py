"""임계값을 바꿔도 결론이 유지되는가.

왜 필요한가
  분석에는 숫자로 된 선택이 여럿 들어간다. 그중 일부는 외부 출처로 정당화되지만,
  일부는 분석자가 정한 값이다. 정당화할 수 없는 값을 그대로 두면 "왜 하필 그 값인가"에
  답할 수 없다. 그럴 때 쓸 수 있는 답은 하나다. **값을 바꿔 보고 결론이 바뀌는지 보인다.**
  결론이 바뀌지 않으면 그 값은 결론의 근거가 아니다.

출처가 있는 선택 (보고서에 출처와 함께 적는다)
  pChEMBL >= 5.0   10 uM. ChEMBL 이 정의한 활성 지표이며 흔히 쓰는 하한이다.
  STRING >= 700    STRING 이 'high confidence' 로 정의한 등급이다.
  IDF 가중          Sparck Jones(1972)가 제안한 희소성 가중을 노드에 적용한 것이다.

분석자가 정한 값 (여기서 흔들어 본다)
  INFERRED_WEIGHT = 0.5   추론 연결에 준 가중치. 0.5 를 고를 이유가 따로 없다.
  STRING 이웃 상한 25     표적당 가져온 이웃 수. 25 를 고를 이유가 따로 없다.
  동시보고 >= 3           유형 분류에 요구한 최소 사건 수.

무엇을 보는가
  세 가지를 본다. 상위 20쌍이 얼마나 유지되는가, 전체 순위 상관이 얼마인가,
  그리고 **주 결과**인 FAERS 신호와의 상관이 부호와 유의성을 유지하는가.

출력
  experiment/tables/threshold_sensitivity.csv
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"

BASE_INFERRED_W = 0.5
BASE_STRING_CAP = 25
BASE_MIN_EVENT = 3


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def build_sets(nodes: list[dict], inferred_w: float, string_cap: int
               ) -> dict[str, dict]:
    """노드 표를 다시 읽어 물질 -> {노드: 가중치} 를 만든다.

    STRING 이웃은 물질마다 점수가 높은 순으로 string_cap 개만 남긴다.
    캐시가 required_score=700, 표적당 25개로 받아 둔 자료이므로 상한을 내리는
    방향으로만 바꿀 수 있다. 올리는 쪽은 자료가 없어 시도하지 않는다.
    """
    # STRING 행은 **(물질, 표적 유전자)** 묶음으로 모아 점수 순으로 자른다.
    # 원래 수집이 '표적 하나당 최대 25개 이웃' 이었으므로 상한도 같은 단위여야 한다.
    # 물질 단위로 자르면 기준값조차 재현되지 않는다 (물질당 노드는 중앙값 50개다).
    import re as _re
    by_target: dict[tuple[str, str], list[tuple[float, str]]] = defaultdict(list)
    others: list[dict] = []
    for r in nodes:
        if r["node_type"] == "STRING_NB":
            # evidence 예: "high-confidence partner of target SLC6A2 (combined score 0.842)"
            ms = _re.search(r"combined score ([0-9.]+)", r.get("evidence", ""))
            mt = _re.search(r"target (\w+)", r.get("evidence", ""))
            sc = float(ms.group(1)) if ms else 0.0
            by_target[(r["ids_code"], mt.group(1) if mt else "?")].append((sc, r["node_id"]))
        else:
            others.append(r)

    out: dict[str, dict] = defaultdict(dict)
    for r in others:
        k = (r["node_type"], r["node_id"])
        w = 1.0 if r["link_type"] == "observed" else inferred_w
        out[r["ids_code"]][k] = max(out[r["ids_code"]].get(k, 0.0), w)
    for (ids, _target), lst in by_target.items():
        for _, node in sorted(lst, key=lambda x: -x[0])[:string_cap]:
            k = ("STRING_NB", node)
            out[ids][k] = max(out[ids].get(k, 0.0), inferred_w)
    return out


def score_all(sets: dict[str, dict]) -> dict[frozenset, float]:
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
        out[frozenset((a, b))] = sum(idf[k] * min(sets[a][k], sets[b][k])
                                     for k in na if k in nb)
    return out


def main() -> None:
    nodes = rd(TAB / "nodes_long.csv")
    inter = rd(TAB / "faers_interaction.csv")
    names = {}
    for r in inter:
        names[r["ids_a"]] = r["name_a"]
        names[r["ids_b"]] = r["name_b"]

    base_sets = build_sets(nodes, BASE_INFERRED_W, BASE_STRING_CAP)
    base_sc = score_all(base_sets)
    base_top20 = set(sorted(base_sc, key=lambda k: -base_sc[k])[:20])

    def evaluate(label: str, knob: str, value, sets, min_event: int) -> dict:
        sc = score_all(sets)
        ranked = sorted(sc, key=lambda k: -sc[k])
        top20 = set(ranked[:20])
        common = [k for k in sc if k in base_sc]
        rho_rank, _ = spearmanr([sc[k] for k in common], [base_sc[k] for k in common])

        use = [r for r in inter
               if r.get("pair_has_antiseizure_drug") == "no"
               and r.get("usable") == "yes"
               and int(r["n_AB_event"]) >= min_event]
        xs, ys = [], []
        for r in use:
            k = frozenset((r["ids_a"], r["ids_b"]))
            if k in sc:
                xs.append(sc[k])
                ys.append(float(r["omega"]))
        rho, p = spearmanr(xs, ys) if len(xs) > 5 else (float("nan"), float("nan"))
        top = ranked[0]
        d = {"knob": knob, "value": value, "setting": label,
             "n_pairs_in_validation": len(xs),
             "spearman_rho_vs_omega": round(float(rho), 4), "p_vs_omega": f"{p:.3g}",
             "same_sign_as_base": "yes" if (rho < 0) else "no",
             "spearman_rho_vs_base_ranking": round(float(rho_rank), 4),
             "top20_kept": len(top20 & base_top20),
             "top_pair": " + ".join(sorted(names.get(x, x) for x in top))}
        print(f"  {label:34} rho={rho:+.4f} (p={p:.3g})  n={len(xs):3}  "
              f"순위상관={rho_rank:.4f}  top20 {len(top20 & base_top20)}/20")
        return d

    rows = []
    print("기준값: 추론 가중 0.5, STRING 이웃 25, 동시보고 >= 3")
    rows.append(evaluate("baseline", "-", "-", base_sets, BASE_MIN_EVENT))

    print("\n1) 추론 연결 가중치 (근거 없이 0.5 로 정한 값)")
    for w in (0.25, 0.75, 1.0):
        rows.append(evaluate(f"inferred weight = {w}", "inferred_weight", w,
                             build_sets(nodes, w, BASE_STRING_CAP), BASE_MIN_EVENT))

    print("\n2) 표적당 STRING 이웃 상한 (근거 없이 25 로 정한 값)")
    for cap in (5, 10, 15):
        rows.append(evaluate(f"STRING neighbours per target <= {cap}", "string_cap", cap,
                             build_sets(nodes, BASE_INFERRED_W, cap), BASE_MIN_EVENT))

    print("\n3) 유형 분류에 요구한 최소 동시보고 수")
    for ev in (5, 10, 20):
        rows.append(evaluate(f"co-reports >= {ev}", "min_co_reports", ev,
                             base_sets, ev))

    with open(TAB / "threshold_sensitivity.csv", "w", newline="",
              encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\n  wrote experiment/tables/threshold_sensitivity.csv ({len(rows)} rows)")

    neg = sum(1 for r in rows if r["same_sign_as_base"] == "yes")
    sig = sum(1 for r in rows if r["p_vs_omega"] != "nan" and float(r["p_vs_omega"]) < 0.05)
    print(f"  부호가 유지된 설정 {neg}/{len(rows)}, p<0.05 인 설정 {sig}/{len(rows)}")


if __name__ == "__main__":
    main()
