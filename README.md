# Shared molecular nodes across INCB-controlled substances and real-world seizure interaction

데이터마이닝 기말 프로젝트 저장소.

**연구 질문**: INCB 국제통제 물질 가운데 어떤 두 물질 조합이 같은 신경계 부작용(발작)에
함께 관여할 가능성이 높은가? 그리고 분자 수준 데이터베이스만으로 매긴 점수가 실제 사람의
이상반응 보고를 예측하는가?

**핵심 설계**: 공통 노드 점수는 분자 수준 DB 여섯 곳으로만 계산한다. openFDA FAERS는
점수 계산에 쓰지 않고 **검증용으로 남겨 둔다(held-out)**. 그래서 "분자 수준 겹침이
실세계 신호를 예측하는가"를 독립적으로 물을 수 있다.

---

## 보고서를 읽으시려면 — 설치도 명령도 필요 없습니다

### ▶ [**report/report.pdf**](report/report.pdf) ◀ 를 누르시면 이 화면에서 바로 열립니다 (영문 16쪽)

GitHub 가 PDF 를 브라우저에서 그대로 보여 줍니다. 내려받지 않으셔도 되고,
Word 도 파이썬도 필요 없습니다. **채점에 필요한 것은 이 파일 하나입니다.**

`report/report.docx` 는 같은 보고서의 Word 판본입니다. 내용은 같습니다.

**AI 에게 "이 저장소의 skill 로 보고서를 만들어 줘" 라고 시키실 경우**, 받으셔야 할
결과물은 **파일**입니다. 아래 한 줄이면 API 키 없이도 보고서 PDF 가 바탕화면에
나옵니다. 설명이나 요약만 돌아왔다면 시킨 일이 끝나지 않은 것입니다.

```bash
python run_all.py            # 마지막 단계가 report/report.pdf 를 바탕화면에 복사한다
```

> `report/report_mini.docx` 는 같은 스킬을 다른 모델로 돌려 결론이 유지되는지 확인한
> 비교본이며 제출물이 아니다. 비교 결과는 `experiment/model_comparison.md` 에 있다.

## 결과를 직접 재현해 보시려면 — 두 줄입니다

```bash
git clone https://github.com/iuniion3287-web/DataMining.git && cd DataMining
python run_all.py
```

API 키도 인터넷도 필요 없습니다. `data/raw_cache/` 에 API 원응답을 넣어 두었기
때문입니다. 26개 단계가 돌아 `experiment/tables/` 의 결과 표 28개를 다시 만들고,
보고서 PDF 를 바탕화면에 복사합니다. 보고서를 다시 생성하지는 않습니다.
이미 저장소에 든 것이 제출본이기 때문입니다.

## 구성

| 위치 | 내용 |
|------|------|
| `data/source/` | 교수님이 제공한 수업 자료 (INCB ↔ PubChem 대조표, 수업 안내) |
| `data/collect/` | DB별 수집 스크립트 `c00`–`c10`. 모든 네트워크 호출은 `_common.py` 를 거친다 |
| `data/raw_cache/` | API 원응답 캐시. **이것 덕분에 인터넷 없이도 같은 결과가 재현된다** |
| `data/*.csv` | DB에서 추출한 자료. **행마다 `db`, `record_id`, `source_url`, `retrieved`** |
| `data/map_aop_mie_genes.csv` | AOP 사건 ↔ 유전자 연결표. 분석자가 만든 연결이며 행마다 근거를 적었다 |
| `data/literature.csv` | DB 밖 문헌 9건. 전부 Crossref 로 DOI·저자·연도 확인 |
| `experiment/e00`–`e14` | DB 목록 → 통합 → 점수 → 검증 → 추가분석 → 민감도 → 보정 → 그림 |
| `experiment/tables/` | 분석 결과 CSV 28개. 보고서의 모든 수는 여기서 나온다 |
| `experiment/figures/` | 그림 10장. 전부 matplotlib |
| `experiment/attempt_log.md` | 시도·실수·배운 점·개선 기록 81건 (전체 기록) |
| `experiment/attempt_summary.md` | 위 기록을 주제별로 묶은 표 (보고서 5절에 실리는 것) |
| `experiment/next_steps.csv` | 한계마다 짝지은 해결 방법 (보고서 6절) |
| `skill/evidence-report/` | 보고서 작성 지침 `SKILL.md` 와 자동 점검 스크립트 2개, 분량 통제 고리 시험 1개 |
| **`report/report.docx`** | **최종 제출 보고서 (영문 16쪽)** |
| `report/report_mini.docx` | 같은 스킬을 Solar Mini 4.5 로 돌린 비교본. **제출물이 아니다** |
| `report/build_report.py`, `typeset.py` | 보고서 생성·조판 스크립트 |
| **`report/report.pdf`** | **같은 보고서의 PDF.** 쪽 나눔이 고정되어 어느 환경에서나 16쪽이다 |
| `report/export_pdf.py` | 위 PDF 를 바탕화면에 복사한다. `run_all.py` 의 마지막 단계 |

---

## 재현하기

### 1) 숫자가 맞는지 확인하는 방법 (권장)

```bash
pip install -r requirements.txt

python run_all.py --check      # 입력 파일 점검
python run_all.py              # 수집(캐시 사용) → 분석 → 그림 → 바탕화면에 PDF
python report/export_pdf.py    # PDF 만 다시 바탕화면에 복사
```

돌고 나면 `experiment/tables/` 의 표 28개가 다시 만들어진다. 보고서에 실린 수는
모두 이 표에서 나오므로, 표가 같으면 보고서의 수가 맞는 것이다.

### 2) 보고서를 실제로 다시 만들어 보는 방법

```bash
# .env 에 UPSTAGE_API_KEY 를 넣은 뒤 (.env.example 참고)
python report/build_report.py
```

스킬의 규칙대로 사실 묶음을 만들고 Solar 에 절별로 넘겨 받은 글을 조판한다.
**제출본은 덮이지 않는다.** `report/report.docx` 가 이미 있으면 새로 만든 것을
`report/report_rebuild.docx` 로 따로 둔다. 둘을 나란히 두고 대조할 수 있다.

```bash
python skill/evidence-report/check_report.py report/report_rebuild.docx
```

재현되었다는 것은 **글이 같다는 뜻이 아니다.** 문장은 모델이 쓰므로 매번 달라진다.
상위 후보 조합, 근거의 방향, 핵심 결론, 필수 내용 6가지, 분량이 유지되면 재현된
것이다. 기준은 SKILL.md 9절에 있다. 실제로 Solar Pro 4 와 Solar Mini 4.5 로 각각
만들어 핵심 결론 10개 항목이 모두 일치하는 것을 확인했다
(`experiment/model_comparison.md`).

**키가 없으면** 모델 호출 직전까지만 돌려 볼 수 있다.

```bash
python report/build_report.py --dry      # -> report/facts_dump.md (약 79 KB)
```

CSV 에서 사실 묶음을 만들어 적는다. 보고서의 각 수가 어느 표에서 왔는지가
여기서 드러난다. 빠진 것은 모델 호출뿐이다.

### 3) 스킬이 보고서를 어떻게 만들었는지 보는 방법

`skill/evidence-report/SKILL.md` 가 작성 규칙이고, `report/build_report.py` 가 그
규칙대로 사실 묶음을 만들어 모델에 넘기고 받은 글을 조판한다. 생성 기록은
`report/generation_log.json` 에, 절별 원문은 `report/sections.json` 에 있다.
점검 결과는 아래로 다시 볼 수 있다.

```bash
python skill/evidence-report/check_evidence.py                      # 작성 전 근거 점검
python skill/evidence-report/check_report.py report/report.docx     # 쪽수·문체·필수 절
python skill/evidence-report/test_polish.py                         # 분량 통제 고리 (키 불필요)
```

`run_all.py` 는 마지막에 `report/report.pdf` 를 바탕화면에 복사한다. 변환하지 않고
복사하므로 **누가 어디서 실행해도 바이트까지 같은 파일**이 나오고, Word 나 LibreOffice
가 없어도 된다. 건너뛰려면 `--no-pdf`.

DOCX 를 그때그때 변환하지 않는 이유는 그러면 같은 파일이 나오지 않기 때문이다.
같은 PC 에서 같은 Word 로 두 번 변환해도 변환 시각과 문서 ID 가 박혀 바이트가 다르고,
Word 가 없는 PC 는 LibreOffice 로 조판하므로 쪽 나눔이 달라질 수 있다.

    기준 PDF 자체를 다시 만들려면  python report/export_pdf.py --rebuild

| 파일 | MD5 |
|---|---|
| `report/report.pdf` | `7b2b222c9043c19f7d343c014e329b27` |

수집 단계는 `data/raw_cache/` 를 먼저 본다. 캐시가 있으면 네트워크를 쓰지 않는다.
**새로 내려받으려면** `python run_all.py --refresh`.

API 키는 `.env` 에 둔다 (`.env.example` 참고). `.env` 는 커밋하지 않는다.
키가 없어도 캐시로 전체 분석과 그림이 재현된다.

---

## 보고서는 누가 쓰는가

과제 요건에 따라 **최종 보고서의 문장은 Solar Pro 4 가 생성한다.**

```
report/build_report.py
  → experiment/tables/*.csv 에서 '사실 묶음' 을 만든다
  → skill/evidence-report/SKILL.md 를 지침으로 넣는다
  → Upstage API (model: solar-pro-4) 에 절 단위로 작성을 요청한다
  → report/typeset.py 가 문장·표·그림을 DOCX 로 조판한다
```

모델명·프롬프트·절별 반환 길이는 `report/generation_log.json` 에 남는다.

**보고서 문장이 어색하면 보고서를 직접 고치지 않는다.**
`SKILL.md` 의 규칙을 고쳐 다시 생성한다. 사람이 손대면 다음 재현에서 같은 문제가 반복된다.
`skill/evidence-report/check_report.py` 가 쪽수·금지표현·문단 길이·필수 절·물질명 철자·
참고문헌 URL·한글 포함 여부를 자동으로 점검한다.

생성은 두 패스다. 1차에서 절을 쓰고, 2차에서 같은 모델에게 **"줄바꿈만 넣어라, 단어와
수는 바꾸지 마라"** 고 시킨다(`reflow`). 문장 집합이 달라지면 버린다. 한국어로 쓴
`experiment/attempt_log.md` 도 보고서에 들어갈 때 같은 모델이 영문으로 옮긴다.

---

## 방법 요약

1. **물질 선정** — INCB Yellow List(1961 마약협약)·Green List(1971 향정신협약)에서 46종.
   PubChem CID 가 확정된 행만 쓰고, 수업 자료가 '구조 대조 미확정'으로 표시한 행은 제외했다.
   InChIKey 를 PubChem 으로 다시 조회해 46/46 일치를 확인했다.

2. **노드 수집** — 물질 하나가 연결되는 생물학적 대상을 여섯 종류로 모은다.

   | 노드 | DB | 연결 종류 |
   |---|---|---|
   | TARGET | ChEMBL + UniProt | 관측 |
   | CTD_GENE | CTD | 관측 |
   | PATHWAY | Reactome | 관측 |
   | PHARMGENE | ClinPGx / CPIC | 관측 |
   | STRING_NB | STRING v12 | **추론** (분석자가 한 단계 넓힌 연결) |
   | AOP_EVENT | AOP-Wiki | **추론** (유전자 ↔ 사건 대응은 분석자가 지정) |

3. **점수** — 공통 노드에 역문서빈도(IDF) 가중을 준다.

   ```
   idf(n) = ln( M / df(n) )            M = 물질 수, df(n) = 노드 n 을 가진 물질 수
   score(A,B) = Σ  idf(n) · min(w_A(n), w_B(n))     n ∈ N(A) ∩ N(B)
   ```

   흔한 노드(거의 모든 물질에 붙는 것)는 idf 가 0 에 가까워 점수를 지배하지 못한다.
   단순 개수로 세면 공통 노드가 있는 쌍의 97% 가 동점이지만, 가중을 주면 53% 로 줄어든다.

4. **귀무모형** — 노드 종류 안에서 이중 간선 교환. 노드 빈도(df), 물질의 노드 수,
   물질별 노드 종류 구성을 모두 유지한다. 쌍마다 자기 자신의 귀무분포와 비교한다.

5. **검증** — FAERS 를 꺼내 쌍마다 Ω shrinkage (Norén 등 2008) 를 계산하고,
   3번 점수와의 순위 상관과 AUC 를 본다.

6. **유형 분류** — `Ω₀₂₅ > 0` → synergy, `Ω₉₇₅ < 0` → antagonism,
   구간이 0 을 포함하면 구분하지 않는다. 동시보고 3건 미만은 분류하지 않는다.

---

## 핵심 결과

**공통 노드 점수는 "위험도"가 아니라 "기전 유사성"을 잰다.** 자료를 세 단계로 읽었다.

1. **전체 263쌍에서는 상관이 없었다.** ρ=+0.030 (p=0.63). 여기서 "예측 실패"로 끝낼 뻔했다.
2. **교란을 찾았다.** clobazam 30.6%, phenobarbital 19.4%, midazolam 10.3% — 이들은
   **항경련제**다. 발작 보고가 부작용이 아니라 **적응증**이다(confounding by indication).
   이 약이 든 쌍을 빼고 163쌍으로 다시 계산하니 **ρ=−0.198 (p=0.011)**, 음의 상관이 드러났다.
3. **왜 음수인지 설명하고 검정했다.** Ω의 기대값은 **곱셈적 독립**이므로, 같은 기전으로
   작용하는 두 약은 **용량 가산(Loewe)** 으로 합쳐져 곱셈 척도에서 기대보다 작게 보인다.

   | | 같은 약리군 | 다른 약리군 |
   |---|---|---|
   | 길항으로 분류된 비율 | **49.2%** (32/65) | 19.4% (19/98) |

   **OR = 4.03, Fisher p = 0.00012** (`experiment/tables/mechanism_test.csv`)

**양성 대조 두 가지가 방향을 지지한다.**
- 상승작용 상위에 **오피오이드 + 중추억제제** 조합(hydrocodone+zolpidem, methadone+zolpidem,
  buprenorphine+alprazolam)이 모였다 — 규제 당국이 병용 경고를 붙인 조합군이다.
- 길항 상위에 **morphine + buprenorphine** 이 있다 — 부분작용제가 완전작용제를 경쟁적으로
  길항한다는 교과서적 약리와 일치한다.

**따라서 결론은 "점수가 높으면 위험하다"가 아니다.** 공통 노드 스크리닝은 기전이 비슷한
조합을 찾아 주고, **상승작용은 기전이 상보적일 때 나온다.**

---

## 알아 둘 한계

- **AOP 10 만 OECD 승인(WPHA/WNT Endorsed)** 이다. AOP 223·233·234 는 개발 중이므로
  이들에 기대는 결론은 약하게 적었다 (`data/db_aopwiki_aops.csv` 의 `evidence_tier`).
- **AOP 10 과 AOP 223 은 사건을 하나도 공유하지 않는다.** 둘 다 발작으로 끝나지만
  AOP-Wiki 가 `E613`(Occurrence, Epileptic seizure)과 `E1344`(Increased, seizure)로
  따로 기록한다. 두 종점을 묶은 것은 분석자의 판단이며 그림 2에 점선으로 표시했다.
- **상위 20쌍의 구성은 추론 연결에 의존한다.** 추론 연결을 모두 빼면 전체 순위 상관은
  0.89 로 유지되지만 상위 20쌍 중 10쌍만 남고 1위가 바뀐다 (`experiment/tables/sensitivity.csv`).
- **FAERS 는 자발 보고 자료다.** 발생률이 아니고 보고 편향이 있다. '함께 보고되었다'가
  '함께 복용했다'를 뜻하지 않는다. 복합제는 두 성분 모두에 계수된다.
- **FAERS 에 거의 없는 물질이 있다.** 코카인은 미국에서 처방 의약품으로 쓰이지 않아
  보고가 446건뿐이다. 통제물질이라고 보고가 많은 것이 아니다.
- AOP 연결표에 적은 유전자 가운데 KCNJ6, CACNA1B, GABRB1/B2, GABRG2 는 대상 물질의
  ChEMBL 활성에 없어 실제로는 연결되지 않았다.
- LINCS 유전자 발현 자료는 쓰지 않았다 (`attempt_log.md` 18번, 예정).

---

## 자료 출처와 이용 조건

| DB | 이용 조건 | 조회일 |
|---|---|---|
| INCB Yellow / Green List | 수업 제공 자료. 원본은 incb.org | `data/substances.csv` |
| PubChem (NIH/NLM) | 공개 | 각 CSV 의 `retrieved` |
| ChEMBL (EMBL-EBI) | CC BY-SA 3.0 | 〃 |
| UniProt | CC BY 4.0 | 〃 |
| STRING v12 | CC BY 4.0 | 〃 |
| Reactome | CC0 | 〃 |
| AOP-Wiki | **CC BY-SA** | 〃 |
| CTD | 학술적 이용 허용, 재배포 제한 있음 | 〃 |
| ClinicalTrials.gov | 공개 | 〃 |
| ClinPGx / CPIC | CC BY-SA 4.0 | 〃 |
| openFDA FAERS | 공개. "규제 판단에 사용하지 말 것" 고지 포함 | 〃 |

**안전 범위**: 공개 데이터와 문헌을 이용한 분석이다. 통제물질의 구매·합성·취급·투여,
독성을 강화할 조합이나 용량의 탐색을 다루지 않는다. 여기서 나온 조합은 이상반응을
**예방·감시**할 대상을 고르기 위한 계산 결과이며, 임상적 판단이나 복약 결정에 쓸 수 없다.
