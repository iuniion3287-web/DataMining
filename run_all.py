"""저장소 전체를 한 번에 재현한다.

    python run_all.py              # 수집(캐시 사용) -> 분석 -> 그림
    python run_all.py --check      # 입력 파일만 점검하고 끝낸다
    python run_all.py --analysis   # 수집을 건너뛰고 분석과 그림만
    python run_all.py --report     # 보고서까지 생성 (Solar Pro4, UPSTAGE_API_KEY 필요)
    python run_all.py --refresh    # data/raw_cache 를 무시하고 API 를 다시 호출
    python run_all.py --no-pdf     # 바탕화면 PDF 내보내기를 건너뛴다

마지막에 report/report.docx 를 PDF 로 바꿔 바탕화면에 둔다. API 키가 없어 보고서를
다시 생성할 수 없는 환경에서도 저장소에 들어 있는 DOCX 를 그대로 변환하므로 동작한다.
변환기가 없으면 알리고 넘어갈 뿐, 재현 결과를 실패로 처리하지 않는다.

수집 단계는 data/raw_cache/ 의 원응답을 먼저 본다. 캐시가 있으면 네트워크를 쓰지 않으므로,
인터넷이 없거나 채점 시점에 외부 API 가 응답하지 않아도 같은 결과가 재현된다.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

# 출력은 UTF-8 로 쓴다. 한국어 Windows 의 기본 출력 인코딩은 cp949 이고, 거기에는
# 줄표(—)가 없다. 터미널에 그냥 찍을 때는 Python 이 콘솔 API 를 쓰므로 드러나지
# 않지만, 결과를 파일이나 파이프로 넘기는 순간 UnicodeEncodeError 로 죽는다.
# 채점자가 `python run_all.py > log.txt` 로 돌리면 첫 단계에서 멈춘다.
# line_buffering 도 함께 켠다. 출력을 파일로 넘기면 이 스크립트의 출력은 버퍼에
# 쌓이고 자식 단계들은 곧장 파일에 쓰므로, 순서가 뒤집혀 맨 앞에 찍어야 할 판본
# 경고가 로그 뒤쪽에 묻힌다. 실제로 581줄짜리 로그의 487번째 줄에 있었다.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", line_buffering=True)
    except (AttributeError, ValueError):
        pass
# 자식 단계들도 같은 글자를 찍으므로 함께 맞춘다. setdefault 로는 모자란다.
# 변수가 빈 값으로 설정돼 있으면 setdefault 가 덮지 않아, 자식이 다시 cp949 로 쓴다.
if not os.environ.get("PYTHONIOENCODING"):
    os.environ["PYTHONIOENCODING"] = "utf-8"

ROOT = Path(__file__).resolve().parent

COLLECT = [
    ("c00_substances",     "INCB 대조표에서 분석 대상 46종 선정"),
    ("c01_pubchem",        "PubChem: 구조 식별자 확인"),
    ("c02_chembl",         "ChEMBL: 표적 활성"),
    ("c03_uniprot",        "UniProt: 표적 -> 유전자 표준화"),
    ("c04_string",         "STRING: 표적의 고신뢰 이웃"),
    ("c05_reactome",       "Reactome: 표적이 속한 경로"),
    ("c06_aopwiki",        "AOP-Wiki: 발작 경로의 사건 사슬"),
    ("c07_ctd",            "CTD: 문헌 큐레이션 유전자·질환"),
    ("c08_clinicaltrials", "ClinicalTrials.gov: 연구 조건"),
    ("c09_clinpgx",        "ClinPGx/CPIC: 약물반응 유전자"),
    ("c10_faers",          "openFDA FAERS: 실제 병용 보고 [검증용]"),
]

ANALYSIS = [
    ("e00_db_inventory",        "DB 목록표: 어느 DB가 어느 질문에 답했는가"),
    ("e01_build_nodes",         "DB 통합 -> 물질 x 노드 표"),
    ("e02_score_pairs",         "공통 노드 점수, 동점 분석, 순열 검정"),
    ("e03_faers_validate",      "FAERS 검증과 상호작용 유형 분류"),
    ("e05_extra_analyses",      "추가 점수: 정신질환, 개인별 차이"),
    ("e07_sensitivity",         "반례 점검: 약한 연결을 빼면 바뀌는가"),
    ("e08_aop_mechanism",       "AOP 도달 등급과 '같은 기전' 정의 3종 비교"),
    ("e10_multiplicity",        "유형 분류 다중비교 보정 (BH / Bonferroni)"),
    ("e11_ctd_dependence",      "CTD 한 DB 의존도와 문헌 편향 점검"),
    ("e12_threshold_sensitivity","임계값을 바꿔도 결론이 유지되는가"),
    ("e13_extra_deep",          "추가 점수 심화: 정신질환 두 갈래, 반응 차이 세 경로"),
    ("e04_figures",             "그림 1-4"),
    ("e06_figures_validation",  "그림 5-7"),
    ("e09_figure_mechanism_defs", "그림 9"),
    ("e14_figure_extra_deep",   "그림 10"),
]

NEEDED = [
    "data/source/INCB_PubChem_대조표.xlsx",
    "data/map_aop_mie_genes.csv",
    "skill/evidence-report/SKILL.md",
]


def run(path: Path, title: str) -> bool:
    print(f"\n=== {path.name}  —  {title}")
    t0 = time.time()
    r = subprocess.run([sys.executable, str(path)], cwd=ROOT)
    ok = r.returncode == 0
    print(f"    {'ok' if ok else 'FAILED'}  ({time.time()-t0:.1f}s)")
    return ok


def provenance() -> None:
    """어느 판본으로 돌리는지 먼저 밝힌다.

    예전에 받아 둔 폴더에서 돌리면 그때의 보고서가 그대로 나온다. 파일이 나왔으니
    성공으로 보이지만 내용이 옛것이다. 실제로 일곱 커밋 뒤처진 폴더에서 돌아가
    17쪽 PDF 가 바탕화면에 놓이고, 그날 추가한 수치 두 개가 빠진 일이 있었다.
    해시와 뒤처진 정도를 먼저 찍어 두면 그 사실이 로그 첫 줄에 남는다.
    """
    def git(*args: str) -> str:
        try:
            # 커밋 메시지가 한국어다. 인코딩을 적지 않으면 cp949 로 읽어 깨진다.
            r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                               text=True, encoding="utf-8", errors="replace",
                               timeout=20)
            return r.stdout.strip() if r.returncode == 0 else ""
        except (OSError, subprocess.SubprocessError):
            return ""

    head = git("log", "-1", "--format=%h %ad %s", "--date=format:%Y-%m-%d %H:%M")
    if not head:
        print("판본: git 저장소가 아니다(내려받은 압축본일 수 있다). "
              "최신인지 확인할 수 없으므로 report/report.pdf 의 MD5 를 "
              "README 의 값과 대조한다.")
        return
    print(f"판본: {head}")
    git("fetch", "--quiet", "origin")
    behind = git("rev-list", "--count", "HEAD..origin/main")
    if behind and behind != "0":
        print(f"  ! 이 폴더는 원격보다 {behind}개 커밋 뒤처져 있다. "
              "지금 돌리면 옛 판본의 보고서가 나온다.")
        print("  ! 먼저 'git pull' 하거나 새 폴더에 다시 clone 한다.")
    elif behind == "0":
        print("  원격과 같다.")


def check() -> int:
    print("입력 파일 점검")
    missing = []
    for rel in NEEDED:
        p = ROOT / rel
        print(f"  {'OK  ' if p.exists() else 'MISS'}  {rel}")
        if not p.exists():
            missing.append(rel)
    cache = list((ROOT / "data" / "raw_cache").glob("*.json"))
    print(f"  cache: {len(cache)} cached API responses "
          f"({'offline reproduction possible' if cache else 'network required'})")
    env = ROOT / ".env"
    print(f"  .env : {'present' if env.exists() else 'absent (see .env.example)'}")
    if missing:
        print(f"\n{len(missing)} 개 입력이 없다.")
        return 1
    print("\n입력 점검 통과.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--analysis", action="store_true")
    ap.add_argument("--collect", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--no-pdf", action="store_true",
                    help="바탕화면 PDF 내보내기를 건너뛴다")
    ap.add_argument("--refresh", action="store_true",
                    help="raw_cache 를 무시하고 API 를 다시 호출한다")
    a = ap.parse_args()

    provenance()
    print()
    if a.check:
        return check()
    if check() != 0:
        return 1

    if a.refresh:
        import shutil
        c = ROOT / "data" / "raw_cache"
        if c.exists():
            shutil.move(str(c), str(c.with_name(f"raw_cache_old_{int(time.time())}")))
            print("  기존 캐시를 보관하고 새로 내려받는다.")

    failed = []
    if not a.analysis:
        for mod, title in COLLECT:
            if not run(ROOT / "data" / "collect" / f"{mod}.py", title):
                failed.append(mod)
    if not a.collect:
        for mod, title in ANALYSIS:
            if not run(ROOT / "experiment" / f"{mod}.py", title):
                failed.append(mod)
    if a.report:
        if not run(ROOT / "report" / "build_report.py", "Solar Pro4 로 영문 보고서 생성"):
            failed.append("build_report")

    if not a.no_pdf and not a.collect:
        # 변환기가 없는 환경이 있으므로 실패해도 failed 에 넣지 않는다.
        run(ROOT / "report" / "export_pdf.py", "보고서를 PDF 로 내보내 바탕화면에 저장")

    print("\n" + "=" * 70)
    if failed:
        print(f"FAILED: {', '.join(failed)}")
        return 1
    print("완료. 결과는 experiment/tables/, experiment/figures/, report/ 에 있다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
