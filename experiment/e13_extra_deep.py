"""추가 점수 두 항목을 한 단계 깊게 본다.

이 파일은 `e05_extra_analyses.py` 가 남긴 두 가지 미진함을 메운다.

A. 정신질환 — '치료 목적'과 '독성 보고'를 섞어 세고 있었다.
   CTD 의 direct_evidence 는 두 가지를 구분한다.
     therapeutic        그 물질로 그 질환을 **치료**한다
     marker/mechanism   그 물질이 그 질환과 **연관**된다(표지자이거나 기전이다)
   둘을 합쳐 세면 "두 약이 같은 정신질환에 연결된다"는 말이 두 가지 뜻을 갖는다.
   같은 병을 치료하는 약 둘과, 같은 병을 일으키는 약 둘은 전혀 다른 이야기다.
   이는 본 연구가 항경련제에서 찾아낸 교란(적응증 대 부작용)과 같은 구조다.
   그래서 공유 질환을 두 갈래로 나눠 세고, 각각이 상호작용 유형과 어떻게
   맞물리는지 따로 본다.

B. 개인별 차이 — 대사효소만 보고 있었다.
   ClinPGx/CPIC 가 준 약물유전자는 8종인데, 그중 **가장 많은 두 개**(OPRM1 9건,
   COMT 9건)가 대사효소가 아니라는 이유로 빠져 있었다. 사람마다 약 반응이
   달라지는 경로는 셋이다.
     metabolism  약이 **얼마나 남는가**  (CYP2D6, CYP2B6, CYP2C19, CYP3A5, UGT2B15)
     transport   약이 **어디로 가는가**  (ABCB1)
     response    약이 **얼마나 듣는가**  (OPRM1, COMT)
   세 경로는 뜻이 다르므로 합쳐 세지 않고 나눠 센다.
   또 46종 가운데 자료가 있는 물질이 몇 종인지(결측)도 함께 적는다.

출력
  experiment/tables/extra_psych_split.csv    공유 정신질환을 치료/연관으로 나눈 표
  experiment/tables/extra_psych_test.csv     두 갈래가 상호작용 유형과 맞물리는지
  experiment/tables/extra_pgx_kinds.csv      약물유전자를 세 경로로 나눈 쌍 표
  experiment/tables/extra_pgx_coverage.csv   물질별 자료 유무(결측을 숨기지 않는다)
"""
from __future__ import annotations

import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from scipy.stats import fisher_exact

ROOT = Path(__file__).resolve().parents[1]
DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"

PSYCH_CATS = {"Mental disorder", "Substance-related disorder"}
# 약물유전자를 '사람마다 달라지는 이유'로 나눈다. 분류 근거는 유전자의 기능이다.
PGX_KIND = {
    "CYP2D6": "metabolism", "CYP2B6": "metabolism", "CYP2C19": "metabolism",
    "CYP3A5": "metabolism", "UGT2B15": "metabolism",
    "ABCB1": "transport",
    "OPRM1": "response", "COMT": "response",
}
ND = "additive / not distinguishable"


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


def fisher(a: int, b: int, c: int, d: int) -> tuple[float, float]:
    if min(a + b, c + d) == 0:
        return float("nan"), float("nan")
    return fisher_exact([[a, b], [c, d]])


# ------------------------------------------------------------ A. 정신질환
def psychiatric(inter: list[dict]) -> None:
    dis = rd(DATA / "db_ctd_diseases.csv")
    # 물질 -> {치료로 연결된 정신질환}, {연관으로 연결된 정신질환}
    ther: dict[str, set[str]] = defaultdict(set)
    assoc: dict[str, set[str]] = defaultdict(set)
    name = {}
    for r in dis:
        cats = {c.strip() for c in (r["disease_categories"] or "").split("|")}
        if not (cats & PSYCH_CATS):
            continue
        ev = r.get("direct_evidence", "")
        name[r["ids_code"]] = r["incb_name"]
        if "therapeutic" in ev:
            ther[r["ids_code"]].add(r["disease_name"])
        if "marker/mechanism" in ev:
            assoc[r["ids_code"]].add(r["disease_name"])

    subs = sorted(set(ther) | set(assoc))
    print(f"A) 정신질환 연결이 있는 물질 {len(subs)}종 "
          f"(치료 {len(ther)}종, 연관 {len(assoc)}종)")

    rows = []
    for a, b in combinations(subs, 2):
        st, sa = ther[a] & ther[b], assoc[a] & assoc[b]
        if not st and not sa:
            continue
        rows.append({
            "ids_a": a, "name_a": name.get(a, a), "ids_b": b, "name_b": name.get(b, b),
            "shared_therapeutic": len(st), "shared_marker_mechanism": len(sa),
            "only_therapeutic": "yes" if st and not sa else "no",
            "only_marker_mechanism": "yes" if sa and not st else "no",
            "example_therapeutic": "; ".join(sorted(st)[:3]),
            "example_marker_mechanism": "; ".join(sorted(sa)[:3]),
            "db": "CTD", "evidence": "CTD DirectEvidence field",
        })
    rows.sort(key=lambda r: -(r["shared_marker_mechanism"] + r["shared_therapeutic"]))
    write(TAB / "extra_psych_split.csv", rows)

    n_t = sum(1 for r in rows if r["shared_therapeutic"])
    n_a = sum(1 for r in rows if r["shared_marker_mechanism"])
    n_both = sum(1 for r in rows if r["shared_therapeutic"] and r["shared_marker_mechanism"])
    print(f"   공유가 있는 쌍 {len(rows)}: 치료 공유 {n_t}, 연관 공유 {n_a}, 둘 다 {n_both}")

    # 두 갈래가 상호작용 유형과 맞물리는가. 주 결과와 같은 부분집합을 쓴다.
    usable = {frozenset((r["ids_a"], r["ids_b"])): r for r in inter
              if r.get("pair_has_antiseizure_drug") == "no"
              and r.get("interaction_type") in ("synergy", "antagonism", ND)}
    shared = {frozenset((r["ids_a"], r["ids_b"])): r for r in rows}

    out = []
    for label, pick in (("shares a treated psychiatric disease",
                         lambda r: r["shared_therapeutic"] > 0),
                        ("shares an associated psychiatric disease",
                         lambda r: r["shared_marker_mechanism"] > 0)):
        yes_s = yes_n = no_s = no_n = 0
        for k, ir in usable.items():
            has = k in shared and pick(shared[k])
            syn = ir["interaction_type"] == "synergy"
            if has:
                yes_n += 1
                yes_s += syn
            else:
                no_n += 1
                no_s += syn
        orr, p = fisher(yes_s, yes_n - yes_s, no_s, no_n - no_s)
        out.append({"grouping": label, "pairs_with": yes_n, "synergy_with": yes_s,
                    "pct_with": round(100 * yes_s / yes_n, 1) if yes_n else "",
                    "pairs_without": no_n, "synergy_without": no_s,
                    "pct_without": round(100 * no_s / no_n, 1) if no_n else "",
                    "odds_ratio": round(orr, 3), "fisher_p": f"{p:.3g}"})
        print(f"   {label:42} {yes_s}/{yes_n} vs {no_s}/{no_n}  "
              f"OR={orr:.2f} p={p:.3g}")
    write(TAB / "extra_psych_test.csv", out)


# -------------------------------------------------- B. 개인별 부작용 차이
def pharmacogenomic(inter: list[dict], subs_all: list[dict]) -> None:
    pgx = rd(DATA / "db_clinpgx_pairs.csv")
    by_sub: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    level: dict[tuple[str, str], str] = {}
    name = {}
    for r in pgx:
        g = r["gene_symbol"]
        kind = PGX_KIND.get(g, "other")
        by_sub[r["ids_code"]][kind].add(g)
        level[(r["ids_code"], g)] = r.get("cpic_level", "")
        name[r["ids_code"]] = r["incb_name"]

    have = set(by_sub)
    print(f"\nB) 약물유전자 자료가 있는 물질 {len(have)}/{len(subs_all)}종")
    for kind in ("metabolism", "transport", "response"):
        genes = sorted({g for s in by_sub.values() for g in s.get(kind, ())})
        n = len([1 for s in by_sub.values() if s.get(kind)])
        print(f"   {kind:11} 물질 {n:2}종  유전자 {genes}")

    # 결측을 숨기지 않는다
    cov = []
    for s in subs_all:
        k = by_sub.get(s["ids_code"], {})
        cov.append({"ids_code": s["ids_code"], "incb_name": s["incb_name"],
                    "group": s["group"],
                    "metabolism": ";".join(sorted(k.get("metabolism", ()))) or "-",
                    "transport": ";".join(sorted(k.get("transport", ()))) or "-",
                    "response": ";".join(sorted(k.get("response", ()))) or "-",
                    "has_any": "yes" if k else "no",
                    "db": "ClinPGx / CPIC"})
    write(TAB / "extra_pgx_coverage.csv", cov)

    rows = []
    for a, b in combinations(sorted(have), 2):
        sh = {k: by_sub[a][k] & by_sub[b][k] for k in ("metabolism", "transport", "response")}
        if not any(sh.values()):
            continue
        lv = [level.get((a, g), "") for k in sh for g in sh[k]] + \
             [level.get((b, g), "") for k in sh for g in sh[k]]
        best = min((x for x in lv if x), default="")
        rows.append({
            "name_a": name.get(a, a), "name_b": name.get(b, b),
            "shared_metabolism": ";".join(sorted(sh["metabolism"])) or "-",
            "shared_transport": ";".join(sorted(sh["transport"])) or "-",
            "shared_response": ";".join(sorted(sh["response"])) or "-",
            "n_kinds_shared": sum(1 for v in sh.values() if v),
            "best_cpic_level": best,
            "interpretation": (
                "exposure varies together" if sh["metabolism"] else
                "distribution varies together" if sh["transport"] else
                "response varies together"),
            "db": "ClinPGx / CPIC",
        })
    rows.sort(key=lambda r: (-r["n_kinds_shared"], r["best_cpic_level"] or "z"))
    write(TAB / "extra_pgx_kinds.csv", rows)
    for k in ("metabolism", "transport", "response"):
        n = sum(1 for r in rows if r[f"shared_{k}"] != "-")
        print(f"   {k:11} 공유 쌍 {n:3}")

    # 약물유전자를 공유하는 것이 상호작용 유형과 맞물리는가.
    # 검정을 건너뛰고 "표본이 작다"고만 적으면 판단을 미룬 것이다. 돌려 보고
    # 결과가 없으면 없다고 적는다. 음성 결과도 결과다.
    nm = {}
    for r in inter:
        nm[r["ids_a"]] = r["name_a"]
        nm[r["ids_b"]] = r["name_b"]
    usable = {frozenset((nm.get(r["ids_a"], r["ids_a"]), nm.get(r["ids_b"], r["ids_b"]))): r
              for r in inter
              if r.get("pair_has_antiseizure_drug") == "no"
              and r.get("interaction_type") in ("synergy", "antagonism", ND)}
    shares = {frozenset((r["name_a"], r["name_b"])) for r in rows}
    with_n = with_s = without_n = without_s = 0
    for k, ir in usable.items():
        syn = ir["interaction_type"] == "synergy"
        if k in shares:
            with_n += 1
            with_s += syn
        else:
            without_n += 1
            without_s += syn
    orr, p = fisher(with_s, with_n - with_s, without_s, without_n - without_s)
    n_have = sum(1 for r in cov if r["has_any"] == "yes")
    test = [{
        "comparison": "pair shares a pharmacogene vs pair does not",
        "pairs_with": with_n, "synergy_with": with_s,
        "pct_with": round(100 * with_s / with_n, 1) if with_n else "",
        "pairs_without": without_n, "synergy_without": without_s,
        "pct_without": round(100 * without_s / without_n, 1) if without_n else "",
        "odds_ratio": round(orr, 3), "fisher_p": f"{p:.3g}",
        "substances_with_data": f"{n_have}/{len(cov)}",
        "reading": ("no association detected; a pair without a shared gene is often a pair "
                    "without data, so this is not evidence that genotype does not matter"),
    }]
    write(TAB / "extra_pgx_test.csv", test)
    print(f"   공유 여부와 상승작용: {with_s}/{with_n} vs {without_s}/{without_n}  "
          f"OR={orr:.3f} p={p:.3g}  (자료 있는 물질 {n_have}/{len(cov)})")


def main() -> None:
    inter = rd(TAB / "faers_interaction.csv")
    subs = rd(DATA / "substances.csv")
    psychiatric(inter)
    pharmacogenomic(inter, subs)


if __name__ == "__main__":
    main()
