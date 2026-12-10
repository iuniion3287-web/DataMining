"""AOP 를 분석의 뼈대로 쓰고, '같은 기전'의 정의를 세 가지로 나눠 검정한다.

이 파일은 보고서 초고를 읽고 찾아낸 두 가지 약점을 메운다.

약점 1 — AOP 가 결과에 기여하지 않는다.
  AOP_EVENT 노드가 4개뿐이고, 빼도 순위 상관이 1.0 으로 전혀 바뀌지 않았다.
  과제의 출발점인 AOP 가 장식이 되어 있었다.
  원인은 연결 규칙이 '물질의 ChEMBL 표적이 곧 AOP 앵커 유전자일 때'로만 좁았기 때문이다.
  KCNJ6, CACNA1B, GABRB/G, HTR3A 는 어떤 물질의 ChEMBL 활성에도 없어 끊겨 있었다.
  여기서는 **닿는 방식을 세 등급으로 나눠** 기록한다. 등급을 숨기지 않고 같이 적는다.

      direct    물질의 ChEMBL 표적이 앵커 유전자다            (가장 강함)
      one_step  앵커 유전자가 물질 표적의 STRING 이웃이다      (추론)
      lit       앵커 유전자가 물질의 CTD 연관 유전자다          (문헌 기반, 추론)

약점 2 — '같은 기전'을 약리군 라벨로 판정했다.
  오피오이드/각성제/억제제라는 라벨은 거칠다. 같은 오피오이드라도 수용체 선택성이 다르고,
  각성제-각성제 쌍은 5개뿐이라 사실상 근거가 없었다.
  여기서는 정의를 셋으로 나눠 **같은 결론이 유지되는지** 본다.

      group        같은 약리군인가                     (기존, 가장 거칠다)
      target       ChEMBL 표적을 하나라도 공유하는가     (분자 수준 직접 근거)
      aop_entry    같은 AOP 에 **같은 사건**으로 들어가는가 (경로 수준)

  세 정의가 모두 같은 방향을 가리키면 결론이 라벨에 의존하지 않는다는 뜻이다.

덤으로 나오는 것 — AOP 수렴(convergence).
  두 물질이 **같은 AOP 에 서로 다른 사건으로** 들어가면, 같은 경로를 다른 지점에서
  건드리는 것이다. 이것이 보고서가 말하는 '상보적 기전'의 경로 수준 정의다.
  이 쌍들이 상승작용으로 분류되는 비율이 높은지 확인한다.

출력
  experiment/tables/aop_reach.csv             물질 x AOP 사건, 닿는 등급과 근거 유전자
  experiment/tables/mechanism_definitions.csv 정의 세 가지의 2x2 검정 결과
  experiment/tables/aop_convergence.csv       같은 AOP 다른 사건으로 들어가는 쌍
"""
from __future__ import annotations

import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "experiment" / "tables"


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(p: Path, rows: list[dict]) -> None:
    if not rows:
        print(f"  ! {p.name}: 쓸 행이 없다")
        return
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote experiment/tables/{p.name} ({len(rows)} rows)")


# ---------------------------------------------------------------- A. AOP 도달
def build_aop_reach(nodes: list[dict], amap: list[dict]) -> list[dict]:
    """물질이 각 AOP 사건에 어떤 등급으로 닿는지 적는다."""
    # 사건 -> 앵커 유전자 집합
    genes_of: dict[str, set[str]] = defaultdict(set)
    meta: dict[str, dict] = {}
    for r in amap:
        ev = r["event_id"]
        genes_of[ev].add(r["gene_symbol"])
        meta.setdefault(ev, {"aop_id": r["aop_id"], "role": r["role"],
                             "event_title": r["event_title"],
                             "source_url": r["source_url"]})

    # 물질 -> 노드 종류별 유전자 집합
    have: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    name_of, group_of = {}, {}
    for r in nodes:
        have[r["ids_code"]][r["node_type"]].add(r["node_id"])
        name_of[r["ids_code"]] = r["incb_name"]
        group_of[r["ids_code"]] = r["group"]

    rows = []
    for ids, by_type in have.items():
        for ev, anchors in genes_of.items():
            hit_t = anchors & by_type.get("TARGET", set())
            hit_s = anchors & by_type.get("STRING_NB", set())
            hit_c = anchors & by_type.get("CTD_GENE", set())
            if hit_t:
                tier, ev_genes, link = "direct", hit_t, "observed"
            elif hit_s:
                tier, ev_genes, link = "one_step", hit_s, "inferred"
            elif hit_c:
                tier, ev_genes, link = "lit", hit_c, "inferred"
            else:
                continue
            m = meta[ev]
            rows.append({
                "ids_code": ids, "incb_name": name_of[ids], "group": group_of[ids],
                "aop_id": m["aop_id"], "event_id": "E" + ev, "role": m["role"],
                "event_title": m["event_title"],
                "reach_tier": tier, "link_type": link,
                "anchor_genes": ";".join(sorted(ev_genes)),
                "n_anchor_genes_total": len(anchors),
                "db": "AOP-Wiki + ChEMBL/STRING/CTD",
                "source_url": m["source_url"],
            })
    rows.sort(key=lambda r: (r["aop_id"], r["event_id"], r["incb_name"]))
    return rows


# ------------------------------------------------- B. '같은 기전' 세 가지 정의
def fisher(a: int, b: int, c: int, d: int) -> tuple[float, float]:
    """[[a,b],[c,d]] 의 오즈비와 양측 p. scipy 가 없으면 (nan, nan)."""
    try:
        from scipy.stats import fisher_exact
    except ImportError:
        return float("nan"), float("nan")
    return fisher_exact([[a, b], [c, d]])


def main() -> None:
    nodes = rd(OUT / "nodes_long.csv")
    amap = rd(DATA / "map_aop_mie_genes.csv")
    inter = rd(OUT / "faers_interaction.csv")

    print("A) AOP 도달 등급")
    reach = build_aop_reach(nodes, amap)
    write(OUT / "aop_reach.csv", reach)
    by_tier = defaultdict(set)
    for r in reach:
        by_tier[r["reach_tier"]].add(r["ids_code"])
    ev_cov = defaultdict(set)
    for r in reach:
        ev_cov[r["event_id"]].add(r["ids_code"])
    print(f"    닿는 사건 수 {len(ev_cov)}개 (연결표의 사건 {len({r['event_id'] for r in amap})}개 중)")
    for tier in ("direct", "one_step", "lit"):
        print(f"    {tier:9} 물질 {len(by_tier[tier]):2}종")
    for ev, subs in sorted(ev_cov.items()):
        print(f"      {ev:7} 물질 {len(subs):2}종")

    # 물질 -> 표적 / 도달 사건
    targets = defaultdict(set)
    for r in nodes:
        if r["node_type"] == "TARGET":
            targets[r["ids_code"]].add(r["node_id"])
    events = defaultdict(set)
    aops = defaultdict(set)
    for r in reach:
        events[r["ids_code"]].add(r["event_id"])
        aops[r["ids_code"]].add(r["aop_id"])

    # 주 결과와 같은 부분집합을 쓴다: 항경련제 쌍 제외, 분류된 쌍만
    usable = [r for r in inter
              if r.get("pair_has_antiseizure_drug") == "no"
              and r.get("interaction_type") in
              ("synergy", "antagonism", "additive / not distinguishable")]
    print(f"\nB) '같은 기전' 정의 비교  (대상 {len(usable)}쌍, 항경련제 쌍 제외)")

    defs = {
        "group (pharmacological class label)":
            lambda a, b, ga, gb: ga == gb,
        "target (shares >=1 ChEMBL target)":
            lambda a, b, ga, gb: bool(targets[a] & targets[b]),
        "aop_entry (same AOP, same entry event)":
            lambda a, b, ga, gb: bool(events[a] & events[b]),
    }

    out_rows = []
    for label, same_fn in defs.items():
        same_ant = same_tot = diff_ant = diff_tot = 0
        same_syn = diff_syn = 0
        for r in usable:
            a, b = r["ids_a"], r["ids_b"]
            ga, gb = r["group_pair"].split("-")[0], r["group_pair"].split("-")[-1]
            is_same = same_fn(a, b, ga, gb)
            is_ant = r["interaction_type"] == "antagonism"
            is_syn = r["interaction_type"] == "synergy"
            if is_same:
                same_tot += 1
                same_ant += is_ant
                same_syn += is_syn
            else:
                diff_tot += 1
                diff_ant += is_ant
                diff_syn += is_syn
        orr, p = fisher(same_ant, same_tot - same_ant, diff_ant, diff_tot - diff_ant)
        out_rows.append({
            "definition": label,
            "same_n": same_tot, "same_antagonism": same_ant,
            "same_antagonism_pct": round(100 * same_ant / same_tot, 1) if same_tot else "",
            "same_synergy": same_syn,
            "different_n": diff_tot, "different_antagonism": diff_ant,
            "different_antagonism_pct": round(100 * diff_ant / diff_tot, 1) if diff_tot else "",
            "different_synergy": diff_syn,
            "odds_ratio_antagonism": round(orr, 3), "fisher_p": f"{p:.3g}",
        })
        print(f"    {label:40} 같은기전 {same_ant:3}/{same_tot:3} "
              f"({100*same_ant/max(same_tot,1):.1f}%)  다른기전 {diff_ant:3}/{diff_tot:3} "
              f"({100*diff_ant/max(diff_tot,1):.1f}%)  OR={orr:.2f} p={p:.3g}")
    write(OUT / "mechanism_definitions.csv", out_rows)

    # ------------------------------------------------------ C. AOP 수렴
    print("\nC) 같은 AOP 에 서로 다른 사건으로 들어가는 쌍 (경로 수준의 '상보적 기전')")
    # 진입 '사건'으로 나누면 거의 모든 쌍이 겹친다. 한 물질이 AOP 10 에 닿으면
    # E667 과 E64 에 동시에 닿기 때문이다(두 사건이 GABRA1 을 공유한다).
    # 그래서 **같은 AOP 안에서 어느 유전자를 통해 닿았는지**로 나눈다.
    #   겹친다  -> 같은 분자 진입점 (같은 기전)
    #   겹치지 않는다 -> 같은 경로를 다른 분자로 건드린다 (경로 안의 상보적 기전)
    genes_in_aop: dict[tuple[str, str], set[str]] = defaultdict(set)
    for r in reach:
        genes_in_aop[(r["ids_code"], r["aop_id"])] |= set(r["anchor_genes"].split(";"))

    conv_rows = []
    for r in usable:
        a, b = r["ids_a"], r["ids_b"]
        shared_aop = aops[a] & aops[b]
        if not shared_aop:
            continue
        ga = set().union(*(genes_in_aop[(a, x)] for x in shared_aop))
        gb = set().union(*(genes_in_aop[(b, x)] for x in shared_aop))
        kind = ("same AOP, same molecular entry" if ga & gb
                else "same AOP, different molecular entry")
        conv_rows.append({
            "name_a": r["name_a"], "name_b": r["name_b"], "group_pair": r["group_pair"],
            "shared_aop": ";".join("AOP " + x for x in sorted(shared_aop)),
            "entry_genes_a": ";".join(sorted(ga)), "entry_genes_b": ";".join(sorted(gb)),
            "shared_entry_genes": ";".join(sorted(ga & gb)) or "none",
            "convergence": kind,
            "omega": r["omega"], "omega_025": r["omega_025"], "omega_975": r["omega_975"],
            "interaction_type": r["interaction_type"],
        })
    conv_rows.sort(key=lambda r: (r["convergence"], -float(r["omega"] or 0)))
    write(OUT / "aop_convergence.csv", conv_rows)

    same_e = [r for r in conv_rows if r["convergence"].endswith("same molecular entry")]
    diff_e = [r for r in conv_rows if r["convergence"].endswith("different molecular entry")]
    for lab, grp in (("같은 분자로 진입", same_e), ("다른 분자로 진입", diff_e)):
        if not grp:
            continue
        syn = sum(1 for r in grp if r["interaction_type"] == "synergy")
        ant = sum(1 for r in grp if r["interaction_type"] == "antagonism")
        print(f"    {lab}  {len(grp):3}쌍   상승 {syn:3} ({100*syn/len(grp):.1f}%)   "
              f"길항 {ant:3} ({100*ant/len(grp):.1f}%)")
    if same_e and diff_e:
        a = sum(1 for r in diff_e if r["interaction_type"] == "synergy")
        b = sum(1 for r in same_e if r["interaction_type"] == "synergy")
        orr, p = fisher(a, len(diff_e) - a, b, len(same_e) - b)
        print(f"    다른 분자 진입이 상승으로 분류될 오즈비 OR={orr:.2f}  p={p:.3g}")


if __name__ == "__main__":
    main()
