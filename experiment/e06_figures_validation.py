"""검증과 유형 분류, 추가 분석 그림. (fig 5, 6, 7)

fig5  분자 수준 점수가 실세계 FAERS 신호를 예측하는가
fig6  상호작용 유형 분류 (상승 / 구분 불가 / 길항)
fig7  추가 점수: 정신질환 연관성과 개인별 차이
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vizstyle as V  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"
FIG = ROOT / "experiment" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
V.apply()

TYPE_ORDER = ["synergy", "additive / not distinguishable", "antagonism"]
TYPE_LABEL = {
    "synergy": "synergy  (Ω₀₂₅ > 0)",
    "additive / not distinguishable": "not distinguishable from independence",
    "antagonism": "antagonism  (Ω₉₇₅ < 0)",
}


def rd(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def short(n: str) -> str:
    return n.title().replace("Gamma-Hydroxybutiric Acid", "GHB")


# ---------------------------------------------------------------- fig 5
def fig5_validation() -> None:
    allrows = [r for r in rd(TAB / "faers_interaction.csv")
               if r["usable"] == "yes" and r["shared_idf"] not in ("", None)]
    if len(allrows) < 10:
        print(f"  (fig5 건너뜀: 쓸 수 있는 쌍 {len(allrows)}개)")
        return
    summ = rd(TAB / "validation_summary.csv")
    clean = [r for r in allrows if r["pair_has_antiseizure_drug"] == "no"]
    conf = [r for r in allrows if r["pair_has_antiseizure_drug"] == "yes"]

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.6),
                             gridspec_kw={"width_ratios": [1.0, 1.0], "wspace": 0.28})

    def panel(ax, rows, head, sub, key):
        V.grid(ax, axis="both")
        ax.axhline(0, color=V.AXIS, lw=1.0, zorder=2)
        x = np.array([float(r["shared_idf"]) for r in rows])
        y = np.array([float(r["omega"]) for r in rows])
        types = [r["interaction_type"] for r in rows]
        for t in TYPE_ORDER:
            m = [i for i, tt in enumerate(types) if tt == t]
            if m:
                ax.scatter(x[m], y[m], s=28, marker=V.STATUS_MARK[t], color=V.STATUS[t],
                           edgecolor="white", linewidth=0.6, zorder=4, label=TYPE_LABEL[t])
        if len(x) > 2:
            b, a = np.polyfit(x, y, 1)
            xs = np.linspace(x.min(), x.max(), 50)
            ax.plot(xs, a + b * xs, color=V.INK2, lw=1.6, ls="--", zorder=3)
        s = next((d for d in summ if d["analysis"] == key), None)
        if s:
            ax.text(0.03, 0.04,
                    f"Spearman ρ = {s['spearman_rho_idf']}   (p = {s['p_idf']})\n"
                    f"n = {s['n_pairs']} pairs",
                    transform=ax.transAxes, va="bottom", ha="left", fontsize=8.4, color=V.INK,
                    zorder=6,
                    bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                              edgecolor=V.GRID, alpha=0.95))
        ax.set_xlabel("shared-node score from molecular databases (IDF-weighted)")
        ax.set_ylabel("Ω  —  FAERS interaction signal")
        V.title(ax, head, sub)

    panel(axes[0], allrows, "(a) All pairs",
          "Confounded: antiseizure drugs are given to people who already have seizures.",
          "all usable pairs")
    panel(axes[1], clean, "(b) Antiseizure-indication pairs removed",
          "The association becomes negative: more shared nodes, weaker interaction signal.",
          "excluding antiseizure drugs")
    axes[1].legend(loc="upper right", fontsize=7.2)
    fig.suptitle("Molecular overlap does not predict synergy — once indication bias is removed, "
                 "it predicts the opposite",
                 x=0.0, ha="left", fontsize=10.8, fontweight="bold", color=V.INK)
    fig.text(0.0, 0.925, f"FAERS was never used to compute the x axis. "
             f"{len(conf)} of {len(allrows)} pairs contain a drug with an approved "
             f"antiseizure indication and are dropped in panel (b).",
             fontsize=7.8, color=V.INK2)
    fig.subplots_adjust(top=0.80)
    V.savefig(fig, FIG / "fig5_validation.png")


# ---------------------------------------------------------------- fig 8
def fig8_mechanism() -> None:
    gp = rd(TAB / "mechanism_analysis.csv")
    test = rd(TAB / "mechanism_test.csv")
    if not gp:
        print("  (fig8 건너뜀)")
        return
    gp.sort(key=lambda r: -float(r["pct_synergy"]))

    def lab(r):
        a, b = r["group_pair"].split("-")
        star = " *" if r["same_mechanism_class"] == "yes" else ""
        return f"{a.title()}\n+ {b.title()}{star}\nn={r['n_pairs']}"

    labels = [lab(r) for r in gp]
    syn = [float(r["pct_synergy"]) for r in gp]
    ant = [float(r["pct_antagonism"]) for r in gp]
    x = np.arange(len(gp))

    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.4),
                             gridspec_kw={"width_ratios": [1.5, 1.0], "wspace": 0.3})

    ax = axes[0]
    V.grid(ax)
    w = 0.38
    ax.bar(x - w / 2, syn, w, color=V.STATUS["synergy"], edgecolor=V.SURFACE, linewidth=1.5,
           label="classified as synergy", zorder=3)
    ax.bar(x + w / 2, ant, w, color=V.STATUS["antagonism"], edgecolor=V.SURFACE, linewidth=1.5,
           label="classified as antagonism", zorder=3)
    for xi, v in zip(x - w / 2, syn):
        ax.annotate(f"{v:.0f}", (xi, v), xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=7, color=V.STATUS["synergy"], fontweight="bold")
    for xi, v in zip(x + w / 2, ant):
        ax.annotate(f"{v:.0f}", (xi, v), xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=7, color=V.STATUS["antagonism"], fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=6.8, linespacing=1.4)
    ax.set_ylabel("share of pairs (%)")
    ax.set_ylim(0, max(syn + ant) * 1.22)
    ax.legend(loc="upper right", fontsize=7.4, ncol=2)
    V.title(ax, "(a) Interaction type by pharmacological pairing",
            "*  both substances act through the same mechanism class.")

    ax = axes[1]
    V.grid(ax)
    rowA = next((t for t in test if t["outcome"] == "antagonism"), None)
    rowS = next((t for t in test if t["outcome"] == "synergy"), None)
    cats = ["antagonism", "synergy"]
    same_v = [float(rowA["same_mechanism_pct"]), float(rowS["same_mechanism_pct"])]
    comp_v = [float(rowA["complementary_pct"]), float(rowS["complementary_pct"])]
    xx = np.arange(2)
    ax.bar(xx - 0.2, same_v, 0.38, color=V.GROUP_COLOR["OPIOID"], edgecolor=V.SURFACE,
           linewidth=1.5, label="same mechanism class", zorder=3)
    ax.bar(xx + 0.2, comp_v, 0.38, color=V.GROUP_COLOR["STIMULANT"], edgecolor=V.SURFACE,
           linewidth=1.5, label="complementary mechanisms", zorder=3)
    for xi, v in zip(xx - 0.2, same_v):
        ax.annotate(f"{v:.1f}%", (xi, v), xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=7.4, color=V.INK2, fontweight="bold")
    for xi, v in zip(xx + 0.2, comp_v):
        ax.annotate(f"{v:.1f}%", (xi, v), xytext=(0, 3), textcoords="offset points",
                    ha="center", fontsize=7.4, color=V.INK2, fontweight="bold")
    ax.set_xticks(xx); ax.set_xticklabels(cats)
    ax.set_ylabel("share of pairs (%)")
    ax.set_ylim(0, max(same_v + comp_v) * 1.42)

    def fmt(t):
        p = float(t["fisher_p"])
        return f"OR = {t['odds_ratio_same_vs_complementary']}\np = {p:.1e}"

    ax.annotate(fmt(rowA), (0, max(same_v[0], comp_v[0]) * 1.10), ha="center",
                fontsize=7.6, color=V.INK, fontweight="bold")
    ax.annotate(fmt(rowS), (1, max(same_v[1], comp_v[1]) * 1.35), ha="center",
                fontsize=7.6, color=V.MUTED)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=7.4)
    V.title(ax, "(b) Same mechanism → antagonism",
            "Fisher exact, two-sided.")
    fig.suptitle("Shared nodes measure mechanistic similarity, and similar mechanisms "
                 "combine sub-multiplicatively",
                 x=0.0, ha="left", fontsize=10.8, fontweight="bold", color=V.INK)
    fig.text(0.0, 0.925, "Pairs containing a drug with an antiseizure indication are excluded "
             "throughout.", fontsize=7.8, color=V.INK2)
    fig.subplots_adjust(top=0.80, bottom=0.22)
    V.savefig(fig, FIG / "fig8_mechanism.png")


# ---------------------------------------------------------------- fig 6
def fig6_interaction_types() -> None:
    # 항경련 적응증 약이 들어간 쌍은 적응증에 의한 교란이 크므로 제외한다.
    # (그림 5b, 그림 8과 같은 부분집합을 쓴다.)
    rows = [r for r in rd(TAB / "faers_interaction.csv")
            if r["usable"] == "yes" and r["pair_has_antiseizure_drug"] == "no"]
    if not rows:
        print("  (fig6 건너뜀)")
        return
    rows.sort(key=lambda r: -float(r["omega"]))
    sel = rows[:12] + rows[-8:]
    seen, pick = set(), []
    for r in sel:
        k = (r["ids_a"], r["ids_b"])
        if k not in seen:
            seen.add(k); pick.append(r)
    pick = pick[::-1]

    y = np.arange(len(pick))
    om = np.array([float(r["omega"]) for r in pick])
    lo = np.array([float(r["omega_025"]) for r in pick])
    hi = np.array([float(r["omega_975"]) for r in pick])
    types = [r["interaction_type"] for r in pick]

    fig, ax = plt.subplots(figsize=(8.8, max(4.6, 0.33 * len(pick) + 2.1)))
    V.grid(ax, axis="x")
    ax.axvline(0, color=V.INK2, lw=1.3, zorder=3)
    for i, t in enumerate(types):
        c = V.STATUS[t]
        ax.plot([lo[i], hi[i]], [y[i], y[i]], color=c, lw=2.2, solid_capstyle="round", zorder=4)
        ax.scatter([om[i]], [y[i]], s=58, marker=V.STATUS_MARK[t], color=c,
                   edgecolor="white", linewidth=0.8, zorder=5)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{short(r['name_a'])} + {short(r['name_b'])}" for r in pick], fontsize=7.4)
    for i, r in enumerate(pick):
        ax.annotate(f"{r['n_AB_event']} / {r['n_AB']}", (hi[i], y[i]), xytext=(6, 0),
                    textcoords="offset points", va="center", fontsize=6.6, color=V.MUTED)
    ax.set_xlabel("Ω  (log₂ observed / expected co-reported seizure)  with 95% credible interval")
    ax.set_ylim(-0.8, len(pick) - 0.2)
    pad = (hi.max() - lo.min()) * 0.16
    ax.set_xlim(lo.min() - pad * 0.4, hi.max() + pad)
    ax.legend(handles=[Line2D([], [], marker=V.STATUS_MARK[t], ls="", markersize=8,
                              color=V.STATUS[t], label=TYPE_LABEL[t]) for t in TYPE_ORDER],
              loc="lower right", fontsize=7.6)
    fig.suptitle("Interaction type for the pairs with the strongest signal in each direction",
                 x=0.0, ha="left", fontsize=10.8, fontweight="bold", color=V.INK)
    fig.text(0.0, 0.955,
             "Expected count is computed from each drug alone (Norén et al. 2008). "
             "Right-hand numbers: seizure co-reports / all co-reports. "
             "Pairs containing a drug with an antiseizure indication are excluded.",
             fontsize=7.6, color=V.INK2)
    fig.subplots_adjust(top=0.90)
    V.savefig(fig, FIG / "fig6_interaction_types.png")


# ---------------------------------------------------------------- fig 7
def fig7_extra() -> None:
    psy = rd(TAB / "extra_psychiatric.csv")
    pgx = rd(TAB / "extra_pharmacogenomic.csv")
    if not psy and not pgx:
        print("  (fig7 건너뜀)")
        return
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.8),
                             gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.3})

    # (a) 정신질환 노드 공유 vs 주 점수
    ax = axes[0]
    V.grid(ax, axis="both")
    use = [r for r in psy if r["shared_idf_main"] not in ("", None)]
    if use:
        x = np.array([float(r["shared_idf_main"]) for r in use])
        yv = np.array([int(r["n_shared_psychiatric_diseases"]) for r in use])
        gp = ["-".join(sorted([r["group_a"], r["group_b"]])) for r in use]
        for g in V.GROUP_ORDER:
            m = [i for i, v in enumerate(gp) if v == f"{g}-{g}"]
            if m:
                ax.scatter(x[m], yv[m], s=26, color=V.GROUP_COLOR[g], edgecolor="none",
                           alpha=0.85, zorder=4, label=f"{V.GROUP_LABEL[g]} pair")
        m = [i for i, v in enumerate(gp) if v.split("-")[0] != v.split("-")[1]]
        ax.scatter(x[m], yv[m], s=18, color=V.MUTED, edgecolor="none", alpha=0.45,
                   zorder=3, label="across two groups")
        # 라벨이 겹치지 않도록 위아래로 번갈아 띄운다.
        offs = [(8, 6), (8, -12), (-8, 10), (-8, -14)]
        tops = sorted(use, key=lambda r: -int(r["n_shared_psychiatric_diseases"]))[:4]
        for k, r in enumerate(tops):
            dx, dy = offs[k % len(offs)]
            ax.annotate(f"{short(r['name_a'])} + {short(r['name_b'])}",
                        (float(r["shared_idf_main"]), int(r["n_shared_psychiatric_diseases"])),
                        xytext=(dx, dy), textcoords="offset points", fontsize=6.6,
                        color=V.INK2, ha="left" if dx > 0 else "right",
                        bbox=dict(boxstyle="round,pad=0.12", facecolor=V.SURFACE,
                                  edgecolor="none", alpha=0.85))
        ax.legend(loc="upper left", fontsize=7.2)
    ax.set_xlabel("shared-node score (main analysis)")
    ax.set_ylabel("shared psychiatric disease nodes (CTD, direct evidence)")
    V.title(ax, "(a) Psychiatric association adds a separate axis",
            "Pairs high on one axis are not always high on the other.")

    # (b) 물질 x 약물유전자
    ax = axes[1]
    pairs = rd(DATA / "db_clinpgx_pairs.csv")
    if pairs:
        genes = sorted({r["gene_symbol"] for r in pairs})
        subs = sorted({r["incb_name"] for r in pairs})
        lvl: dict[tuple[str, str], str] = {}
        for r in pairs:
            lvl[(r["incb_name"], r["gene_symbol"])] = r["cpic_level"]
        gi = {g: i for i, g in enumerate(genes)}
        si = {s: i for i, s in enumerate(subs)}
        V.grid(ax, axis="both")
        for (s, g), L in lvl.items():
            strong = bool(L) and L[0] in "AB"
            ax.scatter([gi[g]], [si[s]], s=110 if strong else 60,
                       color=V.STATUS["synergy"] if strong else V.MUTED,
                       marker="s" if strong else "o",
                       edgecolor="white", linewidth=0.7, zorder=4)
            if strong:
                ax.annotate(L, (gi[g], si[s]), fontsize=5.6, color="white",
                            ha="center", va="center", zorder=5, fontweight="bold")
        ax.set_xticks(range(len(genes)))
        ax.set_xticklabels(genes, rotation=38, ha="right", fontsize=7)
        ax.set_yticks(range(len(subs)))
        ax.set_yticklabels([short(s) for s in subs], fontsize=7)
        ax.set_xlim(-0.6, len(genes) - 0.4); ax.set_ylim(-0.6, len(subs) - 0.4)
        ax.legend(handles=[
            Line2D([], [], marker="s", ls="", markersize=8, color=V.STATUS["synergy"],
                   label="CPIC level A or B (strong)"),
            Line2D([], [], marker="o", ls="", markersize=7, color=V.MUTED,
                   label="CPIC level C or D"),
        ], loc="upper center", bbox_to_anchor=(0.5, -0.30), ncol=2, fontsize=7.2)
    V.title(ax, "(b) Which gene makes the response differ between people",
            "A pair sharing a polymorphic enzyme carries genotype-dependent risk.")
    V.savefig(fig, FIG / "fig7_extra_analyses.png")


if __name__ == "__main__":
    fig5_validation()
    fig6_interaction_types()
    fig7_extra()
    fig8_mechanism()
