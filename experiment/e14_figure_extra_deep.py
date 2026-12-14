"""그림 10 — 추가 분석 두 가지를 갈래로 나눠 본 결과.

왼쪽: 공유한 정신질환을 '치료 목적'과 '연관 보고'로 나눴을 때 상승작용 비율.
      둘을 합쳐 세면 같은 병을 치료하는 약 둘과 같은 병을 일으키는 약 둘이
      한 칸에 들어간다. 나눠야 뜻이 생긴다.
오른쪽: 사람마다 약 반응이 달라지는 경로 세 가지와, 각 경로를 공유하는 쌍의 수.
      대사만 보면 절반을 놓친다. 응답 경로(OPRM1, COMT)가 가장 크다.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vizstyle as vs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
TAB, FIG = ROOT / "experiment" / "tables", ROOT / "experiment" / "figures"

# 경로 색: 한 색상 계열의 순차 색. 계열 색(약리군)과 겹치지 않게 보라 계열을 쓴다.
KIND_COLOR = {"response": "#5b3f8c", "metabolism": "#8c6fc4", "transport": "#c3b2e0"}
KIND_NOTE = {"metabolism": "how much drug remains", "transport": "where the drug goes",
             "response": "how strongly it acts"}


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> None:
    vs.apply()
    test = rd(TAB / "extra_psych_test.csv")
    kinds = rd(TAB / "extra_pgx_kinds.csv")
    cov = rd(TAB / "extra_pgx_coverage.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0))
    fig.subplots_adjust(wspace=0.42)

    # ---------------- 왼쪽: 정신질환을 두 갈래로 ----------------
    labels = ["Treated by both\n(therapeutic)", "Associated with both\n(marker/mechanism)"]
    with_pct = [float(r["pct_with"]) for r in test]
    without_pct = [float(r["pct_without"]) for r in test]
    x = range(len(test))
    w = 0.36
    vs.grid(ax1)
    b1 = ax1.bar([i - w / 2 for i in x], with_pct, w, color=vs.STATUS["synergy"],
                 label="Pairs that share such a disease", zorder=3)
    b2 = ax1.bar([i + w / 2 for i in x], without_pct, w, color=vs.MUTED,
                 label="Pairs that do not", zorder=3)
    for bars, vals, rows, nk, sk in ((b1, with_pct, test, "pairs_with", "synergy_with"),
                                     (b2, without_pct, test, "pairs_without",
                                      "synergy_without")):
        for bar, v, r in zip(bars, vals, rows):
            ax1.text(bar.get_x() + bar.get_width() / 2, v + 0.6,
                     f"{v:.1f}%\n{r[sk]}/{r[nk]}", ha="center", va="bottom",
                     fontsize=7.5, color=vs.INK2, linespacing=1.3)
    ax1.set_xticks(list(x))
    ax1.set_xticklabels(labels, fontsize=8)
    ax1.set_ylabel("Pairs classified as synergy (%)")
    ax1.set_ylim(0, max(with_pct + without_pct) * 1.45)
    ax1.legend(loc="upper right")
    for i, r in enumerate(test):
        ax1.text(i, -max(with_pct + without_pct) * 0.19,
                 f"OR {r['odds_ratio']}   p {r['fisher_p']}", ha="center", va="top",
                 fontsize=7.5, color=vs.INK)
    vs.title(ax1, "A shared psychiatric disease means two different things",
             "Splitting the CTD evidence field separates treatment from association")

    # ---------------- 오른쪽: 반응 차이의 세 경로 ----------------
    counts, genes = {}, {}
    for k in ("response", "metabolism", "transport"):
        counts[k] = sum(1 for r in kinds if r[f"shared_{k}"] != "-")
        gs = sorted({g for r in kinds if r[f"shared_{k}"] != "-"
                     for g in r[f"shared_{k}"].split(";")})
        genes[k] = ", ".join(gs)
    order = sorted(counts, key=lambda k: counts[k])
    vs.grid(ax2, axis="x")
    ax2.barh(range(len(order)), [counts[k] for k in order],
             color=[KIND_COLOR[k] for k in order], zorder=3, height=0.56)
    for i, k in enumerate(order):
        ax2.text(counts[k] + 0.6, i, f"{counts[k]} pairs", va="center", fontsize=8,
                 color=vs.INK2)
        # 유전자 이름은 막대 안에 둔다. 막대가 짧으면 밖에 둔다.
        inside = counts[k] >= 12
        ax2.text(0.8 if inside else counts[k] + 10.0, i, genes[k], va="center",
                 fontsize=7, fontweight="bold",
                 color=vs.SURFACE if inside else vs.INK2)
    ax2.set_yticks(range(len(order)))
    ax2.set_yticklabels([f"{k}\n{KIND_NOTE[k]}" for k in order], fontsize=8)
    ax2.set_xlabel("Substance pairs sharing a pharmacogene of this kind")
    ax2.set_xlim(0, max(counts.values()) * 1.45)
    n_have = sum(1 for r in cov if r["has_any"] == "yes")
    vs.title(ax2, "Three reasons a combination differs between people",
             f"Pharmacogene data exists for {n_have} of {len(cov)} substances")

    vs.savefig(fig, FIG / "fig10_extra_deep.png")
    print("  wrote experiment/figures/fig10_extra_deep.png")


if __name__ == "__main__":
    main()
