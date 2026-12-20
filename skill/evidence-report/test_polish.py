"""분량 통제 고리가 수렴하는지 모델 없이 점검한다.

    python skill/evidence-report/test_polish.py

`polish()` 는 분량·문장 길이·금지 표현을 한 요청에 모아 고치는 고리다. 이 고리가
수렴하지 않으면 절이 목표 분량을 넘긴 채로 보고서에 실린다. 실제로 6절이 목표
180단어에 351단어(1.95배)로 실린 적이 있다.

고리가 수렴하지 못하는 길은 둘이다.

1. 한 번에 너무 많이 깎으라고 요구하면 모델이 과하게 줄여 돌아오고, 그 후보는
   거부된다. 그래서 한 패스에 22% 까지만 줄이게 하고 남은 거리는 다음 패스에 넘긴다.
2. 거부가 곧 포기이면 후보 하나가 나빴다는 이유로 원문이 그대로 통과한다. 그래서
   거부한 뒤에도 남은 시도를 이어서 쓴다.

모델을 부르지 않는다. `call_solar` 를 정해진 비율로 글을 줄이는 가짜로 바꿔
고리의 수렴만 본다. API 키 없이, 어느 환경에서나 같은 결과가 나온다.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "report"))

import build_report as br  # noqa: E402

TARGET = 180
TOLERANCE = 1.15


def text(n: int, extra: str = "") -> str:
    """n단어짜리 글. 다섯 단어마다 끊어 문장 길이 규칙에 걸리지 않게 둔다."""
    words = ["alpha", "beta", "gamma", "delta", "omega"]
    body = " ".join(words[i % 5] + ("." if i % 5 == 4 else "") for i in range(n))
    return body + ((" " + extra) if extra else "")


def fake_model(ratios: list[float], extra: str = ""):
    """받은 글을 정해진 비율로 줄여 돌려주는 가짜 모델."""
    calls = {"n": 0}

    def call(_sysmsg: str, user: str, _key: str, retries: int = 3) -> str:
        calls["n"] += 1
        current = len(user.split("\n\n", 1)[1].split())
        ratio = ratios[min(calls["n"] - 1, len(ratios) - 1)]
        return text(max(1, int(current * ratio)), extra)

    return call, calls


def case(label: str, start: int, ratios: list[float], *,
         expect_within: bool = True, extra: str = "") -> bool:
    call, calls = fake_model(ratios, extra)
    br.call_solar = call
    out = br.polish(text(start), "6 Limitations", "key", set(), target=TARGET)
    n = len(out.split())
    within = n <= TARGET * TOLERANCE
    ok = within is expect_within
    print(f"  {label:38} {start:4} -> {n:4} words, {calls['n']} calls   "
          f"{'OK' if ok else 'FAIL'}")
    return ok


def main() -> int:
    print("=" * 70)
    print(f"polish() 수렴 점검  (target {TARGET}, 허용 {int(TARGET * TOLERANCE)})")
    print("=" * 70)
    results = [
        # 한 패스에 다 깎지 못해도 여러 패스로 목표에 닿는다.
        case("패스마다 30% 씩 줄이는 모델", 351, [0.7]),
        # 후보 하나가 과하게 줄어도 포기하지 않는다.
        case("첫 후보가 과하게 줄어든 경우", 351, [0.5, 0.8]),
        # 후보 하나가 늘어나도 포기하지 않는다. 포기하면 원문 351단어가 그대로 실린다.
        case("첫 후보가 도리어 늘어난 경우", 351, [1.6, 0.8]),
        # 한 패스에 목표까지 줄여 온 후보는 반드시 받아들인다. 거부 기준의 바닥을
        # 목표가 아니라 단계 목표(원문의 78%)에 두었을 때, 잘 줄인 이 후보가
        # 거부되어 고리가 영영 수렴하지 못했다.
        case("단숨에 목표까지 줄여 온 후보", 336, [170 / 336]),
        # 지우라는 요청에 같은 길이로 버티면, 세 번째 패스부터 '목표 길이로 다시
        # 써라'로 바꾼다. 버티기만으로 목표를 넘긴 절이 실린 적이 있다(6절 457단어).
        case("지우기를 버티다 다시 쓰기로 맞춤", 457, [1.0, 1.0, 180 / 457]),
        # 목표 안이면 모델을 부르지 않는다. 부르면 글만 바뀐다.
        case("이미 목표 안에 있는 절", 190, [0.7]),
        # 줄이면서 없던 수를 지어내면 그 후보는 쓰지 않는다.
        case("없던 수가 섞인 후보는 거부", 351, [0.7], extra="The value is 9.999.",
             expect_within=False),
    ]
    print("=" * 70)
    bad = results.count(False)
    print("RESULT: PASS" if not bad else f"RESULT: FAIL ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
