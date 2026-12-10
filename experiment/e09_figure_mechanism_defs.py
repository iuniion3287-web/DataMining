"""그림 9 — '같은 기전'의 정의를 바꿔도 결론이 유지되는가, 그리고 AOP 도달 등급.

왼쪽: 정의 세 가지(약리군 라벨 / 공유 표적 / 공유 AOP 진입)에서 길항 분류 비율.
      세 정의가 모두 같은 방향이면 결론이 라벨 선택에 의존하지 않는다.
오른쪽: AOP 사건마다 몇 종의 물질이 어떤 등급으로 닿는지.
      막대를 등급으로 쌓아, 추론으로 이은 부분이 얼마인지 숨기지 않고 보인다.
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

# 도달 등급 색: 강한 근거일수록 진하게 (순차 색, 한 색상 계열)
TIER_COLOR = {"direct": "#1b4f8c", "one_step": "#5b93d6", "lit": "#aecbee"}
TIER_LABEL = {"direct": "direct ChEMBL target (observed)",
              "one_step": "one STRING step (inferred)",
              "lit": "CTD literature association (inferred)"}
SHORT = {"group (pharmacological class label)": "Pharmacological\nclass label",
         "target (shares >=1 ChEMBL target)": "Shares a ChEMBL\ntarget",
         "aop_entry (same AOP, same entry event)": "Shares an AOP\nentry event"}


def rd(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> None:
    vs.apply()
    defs = rd(TAB / "mechanism_definitions.csv")
    reach = rd(TAB / "aop_reach.csv")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3))
    fig.subplots_adjust(wspace=0.45)

    # ---------------- 왼쪽: 정의 세 가지 ----------------
    x = range(len(defs))
    w = 0.36
    same = [float(r["same_antagonism_pct"]) for r in defs]
    diff = [float(r["different_antagonism_pct"]) for r in defs]
    vs.grid(ax1)
    b1 = ax1.bar([i - w / 2 for i in x], same, w, color=vs.STATUS["antagonism"],
                 label="Same mechanism", zorder=3)
    b2 = ax1.bar([i + w / 2 for i in x], diff, w, color=vs.MUTED,
                 label="Complementary (different)", zorder=3)
    for bars, vals, rows, key in ((b1, same, defs, "same_n"), (b2, diff, defs, "different_n")):
        for bar, v, r in zip(bars, vals, rows):
            ax1.text(bar.get_x() + bar.get_width() / 2, v + 1.2,
                     f"{v:.1f}%\nn={r[key]}", ha="center", va="bottom",
                     fontsize=7.5, color=vs.INK2, linespacing=1.3)
    ax1.set_xticks(list(x))
    ax1.set_xticklabels([SHORT.get(r["definition"], r["definition"]) for r in defs],
                        fontsize=8)
    ax1.set_ylabel("Pairs classified as antagonism (%)")
    ax1.set_ylim(0, max(same + diff) * 1.42)
    ax1.legend(loc="upper right")
    vs.title(ax1, "Same result under three definitions",
             "Odds ratio and Fisher p are printed below each pair of bars")
    for i, r in enumerate(defs):
        ax1.text(i, -max(same + diff) * 0.17,
                 f"OR {r['odds_ratio_antagonism']}\np {r['fisher_p']}",
                 ha="center", va="top", fontsize=7.5, color=vs.INK, linespacing=1.3)

    # ---------------- 오른쪽: AOP 도달 등급 ----------------
    events: dict[str, dict[str, set]] = {}
    title_of: dict[str, str] = {}
    for r in reach:
        d = events.setdefault(r["event_id"], {t: set() for t in TIER_COLOR})
        d[r["reach_tier"]].add(r["ids_code"])
        title_of[r["event_id"]] = f"{r['event_id']}  AOP {r['aop_id']} {r['role']}"
    order = sorted(events, key=lambda e: -sum(len(s) for s in events[e].values()))
    vs.grid(ax2, axis="x")
    left = [0.0] * len(order)
    for tier in ("direct", "one_step", "lit"):
        vals = [len(events[e][tier]) for e in order]
        ax2.barh(range(len(order)), vals, left=left, color=TIER_COLOR[tier],
                 label=TIER_LABEL[tier], zorder=3, height=0.62)
        left = [a + b for a, b in zip(left, vals)]
    for i, tot in enumerate(left):
        ax2.text(tot + 0.3, i, f"{int(tot)}", va="center", fontsize=8, color=vs.INK2)
    ax2.set_yticks(range(len(order)))
    ax2.set_yticklabels([title_of[e] for e in order], fontsize=8)
    ax2.invert_yaxis()
    ax2.set_xlabel("Substances reaching the event")
    ax2.set_xlim(0, max(left) * 1.18)
    ax2.legend(loc="lower right")
    vs.title(ax2, "How substances reach each AOP event",
             "Darker is stronger evidence; lighter bands are analyst-inferred")

    vs.savefig(fig, FIG / "fig9_mechanism_definitions.png")
    print("  wrote experiment/figures/fig9_mechanism_definitions.png")


if __name__ == "__main__":
    main()
