"""상호작용 유형 분류에 다중비교 보정을 적용한다.

왜 필요한가
  순열 검정(e02)에는 Benjamini-Hochberg 보정을 했지만, **Omega 유형 분류에는 하지
  않았다.** 쌍마다 95% 신용구간이 0을 포함하는지만 보았다.
  163쌍을 각각 95% 수준으로 판정하면, 참값이 모두 0이어도 우연히 구간이 0을 벗어나는
  쌍이 기대값으로 약 8쌍 나온다. 보고서 3.7절이 "최종 조합"으로 내놓은 상승 24쌍 가운데
  몇 개가 우연인지 답할 수 없는 상태였다.

어떻게 보정하는가
  Omega 는 베이즈 축소 추정량이므로 빈도주의 p 값이 바로 나오지 않는다.
  사후분포에서 꼬리 확률을 구해 p 값처럼 쓴다.

      lambda ~ Gamma(n111 + a, 1)                      (Noren 등 2008, a = 0.5)
      Omega  = log2( lambda / (E111 + a) )
      P(Omega <= 0) = P(lambda <= E111 + a) = gammainc(n111 + a, E111 + a)

  상승 방향의 증거는 P(Omega <= 0) 이 작을수록 강하고, 길항 방향은 그 여집합이다.
  양측 p = 2 * min(두 꼬리) 로 두고 Benjamini-Hochberg 로 보정한다.

  보정 방식을 하나만 쓰지 않는다. 더 보수적인 Bonferroni 신용구간
  (양쪽 꼬리를 0.025/m 로 좁힌 구간)도 함께 계산해 셋을 나란히 보고한다.

마지막으로, **핵심 결론이 보정 후에도 버티는지** 확인한다.
  보정된 분류로 '같은 기전 vs 다른 기전'의 길항 비율 검정을 다시 한다.
  보정하면 분류되는 쌍이 줄어드는데, 그래도 방향이 같은지가 중요하다.

출력
  experiment/tables/interaction_multiplicity.csv  쌍마다 보정 전후 분류
  experiment/tables/multiplicity_summary.csv      보정 방식 3가지의 분류 수와 기전 검정
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

from scipy.special import gammainc, gammaincinv
from scipy.stats import fisher_exact

ROOT = Path(__file__).resolve().parents[1]
TAB = ROOT / "experiment" / "tables"

ALPHA = 0.5          # e03 과 같은 축소 모수
Q = 0.05
ND = "additive / not distinguishable"


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(p: Path, rows: list[dict]) -> None:
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote experiment/tables/{p.name} ({len(rows)} rows)")


def tail_p(n111: int, e111: float) -> tuple[float, float]:
    """(P(Omega<=0), 양측 p). 사후분포 Gamma(n111+a, 1) 의 꼬리 확률."""
    lo_tail = float(gammainc(n111 + ALPHA, e111 + ALPHA))   # P(lambda <= E+a)
    two = 2.0 * min(lo_tail, 1.0 - lo_tail)
    return lo_tail, min(1.0, two)


def bh(ps: list[float]) -> list[float]:
    """Benjamini-Hochberg q 값."""
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    q = [0.0] * m
    prev = 1.0
    for rank, i in enumerate(reversed(order), start=1):
        k = m - rank + 1
        prev = min(prev, ps[i] * m / k)
        q[i] = prev
    return q


def bonferroni_ci(n111: int, e111: float, m: int) -> tuple[float, float]:
    """꼬리를 0.025/m 로 좁힌 신용구간."""
    t = 0.025 / max(m, 1)
    lo = math.log2(gammaincinv(n111 + ALPHA, t) / (e111 + ALPHA))
    hi = math.log2(gammaincinv(n111 + ALPHA, 1 - t) / (e111 + ALPHA))
    return lo, hi


def classify(lo: float, hi: float) -> str:
    if lo > 0:
        return "synergy"
    if hi < 0:
        return "antagonism"
    return ND


def mech_test(rows: list[dict], key: str) -> dict:
    """같은 약리군 vs 다른 약리군의 길항 비율 검정. key 는 쓸 분류 열 이름."""
    same_a = same_n = diff_a = diff_n = 0
    for r in rows:
        groups = r["group_pair"].split("-")
        is_same = groups[0] == groups[-1]
        is_ant = r[key] == "antagonism"
        if is_same:
            same_n += 1
            same_a += is_ant
        else:
            diff_n += 1
            diff_a += is_ant
    if not (same_n and diff_n):
        return {"same_n": same_n, "diff_n": diff_n, "odds_ratio": "", "fisher_p": ""}
    orr, p = fisher_exact([[same_a, same_n - same_a], [diff_a, diff_n - diff_a]])
    return {"same_antagonism": same_a, "same_n": same_n,
            "same_pct": round(100 * same_a / same_n, 1),
            "diff_antagonism": diff_a, "diff_n": diff_n,
            "diff_pct": round(100 * diff_a / diff_n, 1),
            "odds_ratio": round(orr, 3), "fisher_p": f"{p:.3g}"}


def main() -> None:
    inter = rd(TAB / "faers_interaction.csv")
    # 주 결과와 같은 부분집합: 항경련제 쌍 제외, 동시보고 3건 이상
    rows = [r for r in inter
            if r.get("pair_has_antiseizure_drug") == "no"
            and r.get("interaction_type") in ("synergy", "antagonism", ND)]
    m = len(rows)
    print(f"대상 {m}쌍 (항경련제 쌍 제외, 동시보고 3건 이상)")
    print(f"95% 구간을 {m}번 쓰면 참값이 모두 0이어도 "
          f"기대 거짓양성 {0.05 * m:.1f}쌍이 나온다.\n")

    ps, out = [], []
    for r in rows:
        n111 = int(r["n_AB_event"])
        e111 = float(r["expected_E111"])
        lo_tail, p2 = tail_p(n111, e111)
        ps.append(p2)
        bl, bh_hi = bonferroni_ci(n111, e111, m)
        out.append({
            "name_a": r["name_a"], "name_b": r["name_b"], "group_pair": r["group_pair"],
            "n_AB_event": n111, "expected_E111": e111, "omega": r["omega"],
            "omega_025": r["omega_025"], "omega_975": r["omega_975"],
            "type_uncorrected": r["interaction_type"],
            "posterior_p_two_sided": f"{p2:.3g}",
            "omega_bonf_lo": round(bl, 4), "omega_bonf_hi": round(bh_hi, 4),
            "type_bonferroni": classify(bl, bh_hi),
        })

    qs = bh(ps)
    for d, q, r in zip(out, qs, rows):
        d["q_value_BH"] = f"{q:.3g}"
        om = float(r["omega"])
        d["type_BH"] = ("synergy" if om > 0 else "antagonism") if q < Q else ND

    out.sort(key=lambda d: float(d["q_value_BH"]))
    write(TAB / "interaction_multiplicity.csv", out)

    print("분류 수 비교")
    summary = []
    for key, label in (("type_uncorrected", "uncorrected 95% interval"),
                       ("type_BH", f"Benjamini-Hochberg q<{Q}"),
                       ("type_bonferroni", "Bonferroni-adjusted interval")):
        syn = sum(1 for d in out if d[key] == "synergy")
        ant = sum(1 for d in out if d[key] == "antagonism")
        nd = sum(1 for d in out if d[key] == ND)
        mt = mech_test(out, key)
        print(f"  {label:32} 상승 {syn:3}  길항 {ant:3}  구분불가 {nd:3}   "
              f"기전검정 OR={mt.get('odds_ratio','-')} p={mt.get('fisher_p','-')}")
        summary.append({"correction": label, "n_pairs": m,
                        "n_synergy": syn, "n_antagonism": ant, "n_not_distinguishable": nd,
                        **mt})
    write(TAB / "multiplicity_summary.csv", summary)

    kept = [d for d in out if d["type_uncorrected"] == "synergy" and d["type_BH"] == "synergy"]
    lost = [d for d in out if d["type_uncorrected"] == "synergy" and d["type_BH"] != "synergy"]
    print(f"\n보정 전 상승 {len(kept) + len(lost)}쌍 중 "
          f"BH 보정 후에도 상승인 쌍 {len(kept)}쌍, 떨어진 쌍 {len(lost)}쌍")
    if kept:
        print("  살아남은 상승 조합:")
        for d in kept:
            print(f"    {d['name_a']} + {d['name_b']:22} omega={d['omega']:>8} "
                  f"q={d['q_value_BH']:>9}  n={d['n_AB_event']}")
    if lost:
        print("  떨어진 조합 (우연일 수 있다):")
        for d in lost[:10]:
            print(f"    {d['name_a']} + {d['name_b']:22} omega={d['omega']:>8} "
                  f"q={d['q_value_BH']:>9}  n={d['n_AB_event']}")


if __name__ == "__main__":
    main()
