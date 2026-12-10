"""보고서에 들어가는 그림을 만든다. 전부 matplotlib.

그림 규칙 (수업 규칙)
  실선 = DB가 기록한 관계(방향 있음)   점선 = 분석자가 제안한 연결(방향 없음)
  색만으로 뜻을 전달하지 않는다. 범례와 직접 라벨을 함께 둔다.

출력: experiment/figures/*.png
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vizstyle as V  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"
FIG = ROOT / "experiment" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
V.apply()


def rd(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- fig 1
def fig1_link_map() -> None:
    """DB 연결 지도: 어떤 식별자로 DB를 이었는가. (보고서 필수 2번)"""
    W, H = 2.05, 0.95
    fig, ax = plt.subplots(figsize=(9.6, 6.2))
    ax.set_xlim(-1.0, 10.4); ax.set_ylim(-0.3, 8.1); ax.axis("off")

    OP, ST, DE = V.GROUP_COLOR["OPIOID"], V.GROUP_COLOR["STIMULANT"], V.GROUP_COLOR["DEPRESSANT"]
    boxes = {
        "INCB":     (0.3, 6.1, "INCB Yellow / Green List", "IDS code, Schedule, CAS", V.MUTED),
        "PubChem":  (0.3, 4.5, "PubChem", "CID, InChIKey, synonyms", OP),
        "ChEMBL":   (2.9, 4.5, "ChEMBL", "molecule → target,\nassay, pChEMBL", OP),
        "UniProt":  (5.5, 4.5, "UniProt", "accession → gene symbol", OP),
        "Reactome": (8.1, 5.9, "Reactome", "pathway stId", DE),
        "STRING":   (8.1, 4.5, "STRING v12", "partner gene (≥700)", DE),
        "AOPWiki":  (8.1, 2.3, "AOP-Wiki", "MIE / KE / AO event ID", DE),
        "CTD":      (2.9, 2.9, "CTD", "curated gene,\ndisease (MeSH)", ST),
        "CPIC":     (5.5, 2.9, "ClinPGx / CPIC", "pharmacogene,\nevidence level", ST),
        "CTgov":    (2.9, 1.3, "ClinicalTrials.gov", "NCT id, condition", ST),
        "FAERS":    (0.3, 0.3, "openFDA FAERS", "co-reported drug, MedDRA PT", V.STATUS["synergy"]),
    }
    pos = {}
    for k, (x, y, name, sub, col) in boxes.items():
        ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.03,rounding_size=0.07",
                                    linewidth=1.4, edgecolor=col, facecolor="white", zorder=4))
        ax.text(x + W / 2, y + H - 0.27, name, ha="center", va="center",
                fontsize=8.6, fontweight="bold", color=V.INK, zorder=5)
        ax.text(x + W / 2, y + 0.26, sub, ha="center", va="center",
                fontsize=6.6, color=V.INK2, zorder=5)
        pos[k] = (x, y)

    def side(k, where):
        x, y = pos[k]
        return {"L": (x, y + H / 2), "R": (x + W, y + H / 2),
                "T": (x + W / 2, y + H), "B": (x + W / 2, y)}[where]

    def path(pts, label, observed=True, lab_at=0.5, lab_off=(0, 0.13), ha="center"):
        st = V.OBSERVED_STYLE if observed else V.INFERRED_STYLE
        col = V.INK2 if observed else V.MUTED
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        ax.plot(xs[:-1], ys[:-1], color=col, lw=st["linewidth"], ls=st["linestyle"],
                solid_capstyle="round", zorder=2)
        ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=12,
                                     color=col, lw=st["linewidth"], ls=st["linestyle"], zorder=2))
        i = max(0, min(len(pts) - 2, int(lab_at * (len(pts) - 1))))
        mx = (pts[i][0] + pts[i + 1][0]) / 2 + lab_off[0]
        my = (pts[i][1] + pts[i + 1][1]) / 2 + lab_off[1]
        ax.text(mx, my, label, ha=ha, va="center", fontsize=6.8, color=col, zorder=6,
                bbox=dict(boxstyle="round,pad=0.14", facecolor=V.SURFACE, edgecolor="none"))

    # 주 흐름 (DB가 기록한 식별자). 라벨은 짧게 두고 자세한 설명은 캡션에 쓴다.
    path([side("INCB", "B"), side("PubChem", "T")], "CID", lab_off=(0.38, 0), ha="left")
    path([side("PubChem", "R"), side("ChEMBL", "L")], "InChIKey", lab_off=(0, 0.60))
    path([side("ChEMBL", "R"), side("UniProt", "L")], "accession", lab_off=(0, 0.60))
    path([side("UniProt", "R"), (7.72, 4.975), (7.72, 6.375), side("Reactome", "L")],
         "accession", lab_at=0.9, lab_off=(0, 0.18))
    path([side("UniProt", "R"), side("STRING", "L")], "gene", lab_off=(0, 0.60))
    path([side("PubChem", "B"), (1.325, 3.375), side("CTD", "L")], "CAS / INN name",
         lab_at=0.0, lab_off=(-0.02, -0.42))
    path([side("CTD", "R"), side("CPIC", "L")], "gene", lab_off=(0, 0.58))

    # 분석자가 제안한 연결
    path([(7.55, 4.70), (7.90, 4.70), (7.90, 2.775), side("AOPWiki", "L")],
         "gene → MIE / KE", observed=False, lab_at=0.5, lab_off=(0.72, 0.55), ha="left")
    path([side("INCB", "L"), (-0.52, 6.575), (-0.52, 1.775), (2.85, 1.775)],
         "generic name", observed=False, lab_at=1.0, lab_off=(-0.55, 0.22))
    path([side("INCB", "L"), (-0.80, 6.575), (-0.80, 0.775), (0.25, 0.775)],
         "generic name", observed=False, lab_at=1.0, lab_off=(-0.30, 0.24))

    ax.text(2.55, 0.775, "held out — never used to build the score",
            fontsize=7.2, color=V.STATUS["synergy"], va="center", fontweight="bold")

    ax.legend(handles=[
        Line2D([], [], color=V.INK2, lw=2.0, ls="-", label="relationship recorded by the database"),
        Line2D([], [], color=V.MUTED, lw=1.6, ls="--", label="link proposed by the analyst"),
    ], loc="lower right", bbox_to_anchor=(1.02, -0.04))
    ax.text(-1.0, 8.05, "How the ten databases were joined, and by which identifier",
            fontsize=11, fontweight="bold", color=V.INK, va="top")
    ax.text(-1.0, 7.68, "Names are never matched on similarity alone: a chemical is joined by InChIKey "
            "and a protein by UniProt accession.",
            fontsize=7.6, color=V.INK2, va="top")
    V.savefig(fig, FIG / "fig1_db_link_map.png")


# ---------------------------------------------------------------- fig 2
def fig2_aop_network() -> None:
    ev = rd(DATA / "db_aopwiki_events.csv")
    kers = rd(DATA / "db_aopwiki_kers.csv")
    if not ev:
        print("  (fig2 건너뜀: AOP 자료 없음)")
        return
    amap = rd(DATA / "map_aop_mie_genes.csv")

    chains = {
        10:  ["667", "64", "669", "682", "616", "613"],
        223: ["1397", "1320", "1398", "1399", "1400", "1401", "1344"],
        233: ["1425", "1426", "1427", "763", "1428"],
        234: ["1425", "1426", "1429", "1430", "1428"],
    }
    title_of = {}
    for r in ev:
        title_of[r["event_id"]] = r["event_title"]
    role_of = {}
    for r in ev:
        role_of[(int(r["aop_id"]), r["event_id"])] = r["role"]

    import textwrap

    aop_color = {10: V.GROUP_COLOR["DEPRESSANT"], 223: V.GROUP_COLOR["STIMULANT"],
                 233: V.GROUP_COLOR["OPIOID"], 234: V.GROUP_COLOR["OPIOID"]}
    aop_label = {10: "AOP 10 · GABA-A picrotoxin site (OECD endorsed)",
                 223: "AOP 223 · serotonin transporter activation",
                 233: "AOP 233 · MOR → K⁺ channel",
                 234: "AOP 234 · MOR → Ca²⁺ channel"}
    aop_short = {10: "AOP 10", 223: "AOP 223", 233: "AOP 233", 234: "AOP 234"}

    DX, R = 1.62, 0.20
    fig, ax = plt.subplots(figsize=(11.4, 7.6))
    ax.set_xlim(-2.5, 11.9); ax.set_ylim(-1.0, 6.9); ax.axis("off")

    yrow = {10: 5.0, 223: 3.45, 233: 1.9, 234: 0.35}
    coord = {}
    for aid, chain in chains.items():
        for i, e in enumerate(chain):
            coord[(aid, e)] = (i * DX, yrow[aid])

    shared = {e for e in title_of if sum(1 for c in chains.values() if e in c) > 1}

    # AOP 233 <-> 234 가 공유하는 사건을 세로 점선으로 이어 network 임을 보인다
    for e in sorted(shared):
        if (233, e) in coord and (234, e) in coord:
            x, y1 = coord[(233, e)]; _, y2 = coord[(234, e)]
            ax.plot([x, x], [y2 + R + 0.06, y1 - R - 0.06], color=V.INK2, lw=1.2,
                    ls=(0, (2, 2)), zorder=2)

    for aid, chain in chains.items():
        col = aop_color[aid]
        for i, e in enumerate(chain):
            x, y = coord[(aid, e)]
            role = role_of.get((aid, e), "KE")
            if e in shared:   # 공유 사건은 바깥 고리를 하나 더 그린다
                ax.scatter([x], [y], s=560, facecolor="none", edgecolor=V.INK2,
                           linewidth=1.6, zorder=3)
            ax.scatter([x], [y], s=330, facecolor=col if role != "AO" else "white",
                       edgecolor=col, linewidth=1.8, zorder=4)
            ax.text(x, y, role, ha="center", va="center", fontsize=7.0, zorder=5,
                    color="white" if role != "AO" else col, fontweight="bold")
            ax.text(x, y - 0.34, f"E{e}", ha="center", va="top", fontsize=7.0,
                    color=V.INK2, fontweight="bold")
            lab = "\n".join(textwrap.wrap(title_of.get(e, e), 19)[:2])
            ax.text(x, y - 0.50, lab, ha="center", va="top", fontsize=5.9, color=V.MUTED,
                    linespacing=1.25)
            if i:
                px, py = coord[(aid, chain[i - 1])]
                ax.annotate("", xy=(x - R, y), xytext=(px + R, py),
                            arrowprops=dict(arrowstyle="-|>", color=col, lw=1.9,
                                            shrinkA=0, shrinkB=0), zorder=3)
        ax.text(-2.45, yrow[aid], aop_short[aid], ha="left", va="center",
                fontsize=9.5, fontweight="bold", color=col)
        ax.text(-2.45, yrow[aid] - 0.26, aop_label[aid].split(" · ")[1],
                ha="left", va="center", fontsize=6.6, color=V.INK2)

    # 분자 수준 사건 -> 유전자 (분석자 연결, 점선)
    gene_by_ev = defaultdict(list)
    for m in amap:
        gene_by_ev[(int(m["aop_id"]), m["event_id"])].append(m["gene_symbol"])
    for (aid, e), genes in gene_by_ev.items():
        if (aid, e) not in coord:
            continue
        x, y = coord[(aid, e)]
        gs = sorted(set(genes))
        g = ", ".join(gs[:3]) + (f" +{len(gs)-3}" if len(gs) > 3 else "")
        ax.plot([x, x], [y + R + 0.04, y + 0.52], color=V.MUTED, lw=1.2, ls="--", zorder=3)
        ax.text(x, y + 0.57, g, ha="center", va="bottom", fontsize=6.4, color=V.INK2,
                style="italic")

    # 두 발작 종점이 식별자 수준에서는 분리되어 있다는 표시
    x1, y1 = coord[(10, "613")]; x2, y2 = coord[(223, "1344")]
    ax.annotate("", xy=(x2 - R - 0.02, y2 + R * 0.6), xytext=(x1 + R * 0.6, y1 - R - 0.02),
                arrowprops=dict(arrowstyle="-", color=V.STATUS["synergy"], lw=1.6,
                                ls=(0, (1.5, 2)), shrinkA=0, shrinkB=0), zorder=3)
    ax.text(11.85, 4.25, "both chains end in seizure,\nbut AOP-Wiki stores it as\ntwo different event IDs\n→ joined by the analyst",
            fontsize=7.2, color=V.STATUS["synergy"], ha="right", va="top", linespacing=1.5)

    ax.legend(handles=[Line2D([], [], color=aop_color[a], lw=2.4, label=aop_label[a])
                       for a in (10, 223, 233, 234)]
              + [Line2D([], [], color=V.MUTED, lw=1.2, ls="--", label="event → gene (proposed by analyst)"),
                 Line2D([], [], marker="o", ls="", markerfacecolor="none",
                        markeredgecolor=V.INK2, markeredgewidth=1.6, markersize=13,
                        label="event shared by two AOPs")],
              loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=3, columnspacing=1.6)
    ax.text(-2.5, 6.85, "Four AOP chains: two end in seizure, two in opioid analgesia",
            fontsize=11, fontweight="bold", color=V.INK, va="top")
    ax.text(-2.5, 6.50, "AOP 233 and AOP 234 share three events and therefore form an AOP network. "
                        "AOP 10 and AOP 223 share none.",
            fontsize=7.8, color=V.INK2, va="top")
    V.savefig(fig, FIG / "fig2_aop_network.png")


# ---------------------------------------------------------------- fig 3
def fig3_tie_breaking() -> None:
    rows = rd(TAB / "tie_analysis.csv")
    rows = [r for r in rows if r.get("pairs") not in ("", "0", None)]
    if not rows:
        print("  (fig3 건너뜀)")
        return
    labels = [r["db_set"] for r in rows]
    x = np.arange(len(rows))
    linked = [int(r["pairs_linked"]) for r in rows]
    total = int(rows[-1]["pairs"])
    tc = [float(r["tie_rate_count_linked_only"]) * 100 for r in rows]
    ti = [float(r["tie_rate_idf_linked_only"]) * 100 for r in rows]

    fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.0))

    # (a) 연결되는 쌍 자체가 늘어난다
    ax = axes[0]
    V.grid(ax)
    ax.bar(x, linked, width=0.6, color=V.GROUP_COLOR["DEPRESSANT"],
           edgecolor=V.SURFACE, linewidth=2, zorder=3)
    for xi, v in zip(x, linked):
        ax.annotate(f"{v}", (xi, v), textcoords="offset points", xytext=(0, 4),
                    ha="center", fontsize=8, color=V.INK2, fontweight="bold")
    ax.axhline(total, color=V.MUTED, lw=1.0, ls="--", zorder=2)
    ax.annotate(f"all {total} pairs", (len(rows) - 0.5, total), textcoords="offset points",
                xytext=(0, 4), ha="right", fontsize=7.5, color=V.MUTED)
    ax.set_xticks(x); ax.set_xticklabels(labels, rotation=22, ha="right", fontsize=7)
    ax.set_ylabel("pairs sharing at least one node")
    ax.set_ylim(0, total * 1.18)
    V.title(ax, "(a) More pairs become comparable")

    # (b) 그중에서도 동점이 줄어든다
    ax = axes[1]
    V.grid(ax)
    ax.plot(x, tc, marker="o", markersize=8, linewidth=2,
            color=V.GROUP_COLOR["STIMULANT"], label="shared-node count (unweighted)", zorder=3)
    ax.plot(x, ti, marker="s", markersize=8, linewidth=2,
            color=V.GROUP_COLOR["OPIOID"], label="IDF-weighted score", zorder=3)
    for xi, v in zip(x, tc):
        ax.annotate(f"{v:.0f}%", (xi, v), textcoords="offset points", xytext=(0, 9),
                    ha="center", fontsize=7.5, color=V.GROUP_COLOR["STIMULANT"], fontweight="bold")
    for xi, v in zip(x, ti):
        ax.annotate(f"{v:.0f}%", (xi, v), textcoords="offset points", xytext=(0, -15),
                    ha="center", fontsize=7.5, color=V.GROUP_COLOR["OPIOID"], fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(labels, rotation=22, ha="right", fontsize=7)
    ax.set_ylabel("pairs that tie with another pair (%)")
    ax.set_ylim(-6, 112)
    ax.legend(loc="lower left")
    V.title(ax, "(b) …and ties are broken, but only when weighted")
    fig.suptitle("A single database cannot rank substance pairs; seven can",
                 x=0.0, ha="left", fontsize=11, fontweight="bold", color=V.INK)
    fig.text(0.0, 0.925, "Among pairs that share at least one node. A pair 'ties' when another "
             "pair has the identical score.", fontsize=7.8, color=V.INK2)
    fig.subplots_adjust(top=0.80)
    V.savefig(fig, FIG / "fig3_tie_breaking.png")


# ---------------------------------------------------------------- fig 4
def fig4_pair_landscape() -> None:
    rows = rd(TAB / "pair_scores.csv")
    if not rows:
        print("  (fig4 건너뜀)")
        return
    fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.8),
                             gridspec_kw={"width_ratios": [1.0, 1.35, ], "wspace": 0.62})

    # (a) 군 조합별 점수 분포
    ax = axes[0]
    V.grid(ax)
    order = ["OPIOID-OPIOID", "DEPRESSANT-STIMULANT", "OPIOID-STIMULANT",
             "DEPRESSANT-OPIOID", "STIMULANT-STIMULANT", "DEPRESSANT-DEPRESSANT"]
    present = [g for g in order if any(r["group_pair"] == g for r in rows)]
    present += sorted({r["group_pair"] for r in rows} - set(present))
    rng = np.random.default_rng(7)
    for i, gp in enumerate(present):
        vals = [float(r["shared_idf"]) for r in rows if r["group_pair"] == gp]
        parts = gp.split("-")
        col = V.GROUP_COLOR[parts[0]] if parts[0] == parts[1] else V.MUTED
        ax.scatter(np.full(len(vals), i) + rng.uniform(-0.17, 0.17, len(vals)), vals,
                   s=11, alpha=0.5, color=col, edgecolor="none", zorder=3)
        ax.scatter([i], [np.median(vals)], marker="_", s=600, linewidth=2.4,
                   color=V.INK, zorder=4)
    ax.set_xticks(range(len(present)))
    ax.set_xticklabels([g.replace("-", "\n+\n").title() for g in present], fontsize=6.6)
    ax.set_ylabel("shared-node score (IDF-weighted)")
    V.title(ax, "(a) Score by pharmacological pairing", "Black bar = median.")

    # (b) 상위 15쌍
    ax = axes[1]
    V.grid(ax, axis="x")
    top = rows[:15][::-1]
    y = np.arange(len(top))
    vals = [float(r["shared_idf"]) for r in top]
    cols = [V.GROUP_COLOR[r["group_a"]] if r["group_a"] == r["group_b"] else V.MUTED for r in top]
    ax.barh(y, vals, height=0.62, color=cols, edgecolor=V.SURFACE, linewidth=2, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r['name_a'].title()} + {r['name_b'].title()}" for r in top], fontsize=7)
    for yi, v, r in zip(y, vals, top):
        ax.annotate(f"{v:.0f}  ({r['shared_count']} nodes)", (v, yi), xytext=(5, 0),
                    textcoords="offset points", va="center", fontsize=6.8, color=V.INK2)
    ax.set_xlim(0, max(vals) * 1.28)
    ax.set_xlabel("shared-node score (IDF-weighted)")
    V.title(ax, "(b) Fifteen highest-scoring pairs", "Grey = pairing across two groups.")
    V.group_legend(axes[0], loc="upper center", bbox_to_anchor=(1.05, -0.18), ncol=3)
    V.savefig(fig, FIG / "fig4_pair_landscape.png")


if __name__ == "__main__":
    fig1_link_map()
    fig2_aop_network()
    fig3_tie_breaking()
    fig4_pair_landscape()
