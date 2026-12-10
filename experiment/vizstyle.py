"""보고서 그림의 공통 스타일. 모든 그림은 matplotlib으로 만든다.

색은 검증된 팔레트에서 가져온다. 세 약리군은 범주형 슬롯 1~3을 쓰고
(이 세 색은 모든 쌍 조합에서 색각 이상 분리 기준을 통과한다),
상호작용 유형은 상태(status) 색을 쓴다. 상태 색은 계열 색으로 쓰지 않는다.

색만으로 뜻을 전달하지 않는다. 범례와 직접 라벨을 항상 함께 둔다.
"""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

# ---- 범주형: 약리군 ----
GROUP_COLOR = {
    "OPIOID":     "#2a78d6",   # slot 1 blue
    "STIMULANT":  "#eb6834",   # slot 2 orange
    "DEPRESSANT": "#1baf7a",   # slot 3 aqua
}
GROUP_LABEL = {
    "OPIOID": "Opioid (MOR)",
    "STIMULANT": "Stimulant / hallucinogen",
    "DEPRESSANT": "CNS depressant (GABA-A)",
}
GROUP_ORDER = ["OPIOID", "STIMULANT", "DEPRESSANT"]

# ---- 상태: 상호작용 유형 (계열 색과 겹치지 않는 고정 색) ----
STATUS = {
    "synergy":     "#d03b3b",   # critical
    "antagonism":  "#2a78d6",   # 반대 극 (diverging blue)
    "additive / not distinguishable": "#898781",   # neutral
    "insufficient reports": "#c3c2b7",
}
STATUS_MARK = {"synergy": "^", "antagonism": "v",
               "additive / not distinguishable": "o", "insufficient reports": "x"}

# ---- 잉크 ----
INK = "#0b0b0b"
INK2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
SURFACE = "#fcfcfb"

# ---- 연결 종류 ----
OBSERVED_STYLE = dict(linestyle="-", linewidth=2.0)
INFERRED_STYLE = dict(linestyle="--", linewidth=1.6)


def apply() -> None:
    mpl.rcParams.update({
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 9,
        "axes.labelcolor": INK2,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelcolor": INK2,
        "ytick.labelcolor": INK2,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "legend.frameon": False,
        "legend.fontsize": 8,
        "text.color": INK,
    })


def grid(ax, axis: str = "y") -> None:
    ax.grid(True, axis=axis, zorder=0)
    ax.set_axisbelow(True)


def title(ax, head: str, sub: str = "") -> None:
    ax.set_title(head, color=INK, pad=14 if sub else 6)
    if sub:
        ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=8, color=INK2, va="bottom")


def group_legend(ax, **kw):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", linestyle="", markersize=7,
                markerfacecolor=GROUP_COLOR[g], markeredgecolor="none", label=GROUP_LABEL[g])
         for g in GROUP_ORDER]
    return ax.legend(handles=h, **kw)


def savefig(fig, path) -> None:
    fig.savefig(path)
    plt.close(fig)
    print(f"  wrote {path.name}")
