---
name: evidence-report
description: 이 저장소의 추출 자료(data/)와 분석 결과(experiment/)를 점검하고, 근거가 추적되는 영문 보고서(20쪽 이하)를 작성하거나 다시 만들 때 사용한다. 저장소 링크를 받아 보고서를 만들 때 가장 먼저 읽는다.
---

# 0. 이 스킬의 역할

이 저장소의 자료만 근거로 **영문 보고서 한 편**을 쓴다.
자료에 없는 내용은 지어내지 않는다. 빠진 것은 목록으로 돌려준다.

보고서 문장이 어색하거나 결론이 달라지면 **보고서 파일을 고치지 말고 이 파일의 규칙을
고쳐서 다시 생성한다.** 보고서를 직접 손보면 다음 재현에서 같은 문제가 반복된다.

---

# 1. 저장소 파악 (가장 먼저)

1. `README.md`의 구성표에서 추출 자료·분석 파일·보고서 위치를 확인한다.
2. `python run_all.py --check` 를 실행해 입력 파일이 모두 있는지 본다.
   실패하면 오류를 기록하고 기존 산출물을 쓰되 보고서의 한계 절에 적는다.
3. 숫자는 **반드시** `experiment/tables/*.csv` 에서 읽는다. 본문에 수를 직접 적지 않는다.

---

# 2. 작성 전 근거 점검 (통과해야 작성한다)

`python skill/evidence-report/check_evidence.py` 를 실행한다. 다음을 자동으로 본다.

1. `data/*.csv` 의 모든 행에 `db`, `record_id`, `source_url`, `retrieved` 가 있는가.
   없는 행은 목록으로 돌려주고 **그 행은 근거로 쓰지 않는다.**
2. 종·조직·단위·조건이 필요한 값(ChEMBL 활성)에 그 정보가 있는가.
   없으면 "condition not stated" 로 표시하고 결론에서 제외한다.
3. 사용 불가 표시가 있는 자료는 근거로 쓰지 않는다.
   `data/db_aopwiki_aops.csv` 의 `citable` 열이 `no` 인 AOP는 **구조 설명에만** 쓴다.
4. `link_type` 이 `inferred` 인 연결은 그림에서 점선, 본문에서 "proposed by the analyst"
   로만 쓴다. 관측된 사실처럼 쓰지 않는다.

점검을 통과하지 못한 항목이 있으면, 보고서를 쓰되 그 항목을 Limitations 절에 적는다.

---

# 3. 보고서 필수 내용 (하나라도 빠지면 미완성)

| # | 내용 | 형식 | 자료 |
|---|------|------|------|
| 1 | 사용한 DB에서 추출한 정보 | **표 1장**: DB · 답한 질문 · 레코드 수 · 파일 | `experiment/tables/db_inventory.csv` |
| 2 | 서로 다른 데이터를 연결한 방법 | **연결 지도 그림** + 식별자·종·조건 설명 | `figures/fig1_db_link_map.png`, `tables/node_summary.csv` |
| 3 | 최종 조합과 **왜 상승작용 가능성이 있는지** | 조합 목록 표 + 근거 3가지(상보적 기전·대사 공유·좁은 신뢰구간) + **반례**·한계 | `tables/pair_scores.csv`, `tables/faers_interaction.csv`, `tables/extra_pharmacogenomic.csv` |
| 4 | DB 밖 논문·공신력 기관 자료 | **저자·연도·DOI·URL 을 모두 적는다.** 하나라도 빠지면 미완성. **블로그·출처 불명 금지** | `data/literature.csv` |
| 5 | 시도·실수·배운 점·개선 결과 | **표 1장**, 완료/예정 구분 | `experiment/attempt_log.md` |
| 6 | 영문, 20쪽 이하, 그림은 matplotlib | — | `experiment/figures/` |

추가 점수 분석(정신질환 연관성, 개인별 부작용 차이)은 **수행했을 때만** 쓴다.
`tables/extra_psychiatric.csv` 와 `tables/extra_pharmacogenomic.csv` 가 비어 있으면
"not attempted" 라고 쓴다.

---

# 4. 용어 (한 개념에 한 이름만 쓴다)

| 용어 | 뜻 |
|---|---|
| AOP | adverse outcome pathway, 독성발현경로 |
| MIE / KE / AO | 분자 개시 사건 / 주요 사건 / 부작용 |
| KER | 두 사건 사이의 방향성 관계 |
| node | 물질이 연결되는 생물학적 대상(유전자·단백질·경로·AOP 사건·질환·약물유전자) |
| shared node | 두 물질이 모두 연결된 노드 |
| **interaction** | 기본 판단. "두 물질이 같은 부작용에 함께 관여할 가능성" |
| additive / synergy / antagonism | 상가 / 상승 / 길항. 혼합 관측치가 있을 때만 쓴다 |
| observed link | DB가 기록한 관계. 그림에서 실선 |
| inferred link | 분석자가 제안한 연결. 그림에서 점선 |

금지: "potentiation", "cross-talk", "interplay" 등 위 표에 없는 동의어를 섞어 쓰지 않는다.

---

# 5. 판단 규칙

- **기본 판단**: 네트워크에서 공통 노드에 많이 연결되는 물질 조합일수록 상호작용이 높다고
  본다. 공통 노드 수와 각 노드가 나온 DB를 함께 쓴다.
- 점수를 쓸 때는 **가중 점수(`shared_idf`)와 단순 개수(`shared_count`)를 함께** 보고한다.
  둘의 순위가 다르면 그 사실을 적는다.
- 점수가 같거나 노드가 한 DB에서만 나오면 순위를 만들지 않고 **"cannot be ranked"** 라고 쓴다.
- **유형 분류(상가/상승/길항)는 `tables/faers_interaction.csv` 의 `omega_025`, `omega_975` 로만
  한다.** 기준:
  `omega_025 > 0` → synergy · `omega_975 < 0` → antagonism · 구간이 0을 포함 → not distinguishable.
  `n_AB_event` 가 3 미만인 쌍은 분류하지 않는다.
- **유형 분류에는 다중비교 보정을 적용한 수를 주 결과로 쓴다**
  (`tables/multiplicity_summary.csv`). 보정 없이 163쌍을 각각 95% 구간으로 판정하면
  기대 거짓양성이 8.2쌍이다. 보정으로 **몇 쌍이 떨어졌는지 반드시 숫자로 적는다.**
  최종 조합 표에는 쌍마다 q 값과 보정 후 유지 여부를 함께 싣는다.
- **적응증에 의한 교란을 반드시 분리해 쓴다.** `faers_interaction.csv` 의
  `pair_has_antiseizure_drug` 가 `yes` 인 쌍은 항경련제가 들어간 쌍이다. 이 약들은 발작
  환자에게 투여되므로 단독 발작 보고율이 매우 높다(`data/map_antiseizure_indication.csv`).
  주 결과는 **이 쌍을 뺀 부분집합**으로 쓰고, 전체 집합 결과는 교란의 크기를 보이는
  용도로만 쓴다.
- **핵심 결론은 "점수가 높으면 위험하다"가 아니다.** 자료가 말하는 것은 다음이다.
  공통 노드 점수는 **기전 유사성**을 잰다. Omega 의 기대값이 곱셈적 독립이므로, 같은 기전으로
  작용하는 두 약은 용량 가산으로 합쳐져 곱셈 척도에서 기대보다 작게 보인다. 그래서 같은
  약리군 쌍은 길항으로 분류되는 비율이 높다(`tables/mechanism_test.csv`).
  **상승작용은 기전이 상보적일 때 나온다.** 이 방향을 뒤집어 쓰지 않는다.
- **숫자로 된 기준에는 반드시 근거를 붙인다.** 활성 하한, 신뢰도 컷오프, 최소 사건 수
  같은 값은 그냥 쓰지 않는다. 둘 중 하나를 적는다.
  (가) DB 나 논문이 정의한 값이면 **출처**를 적는다(`data/literature.csv`).
  (나) 분석자가 정한 값이면 **값을 바꿔 본 결과**를 적는다
  (`tables/threshold_sensitivity.csv`). 결론이 그 값에 의존하지 않음을 보이는 것이
  유일하게 가능한 정당화다. 근거도 흔들어 본 결과도 없는 값은 쓰지 않는다.
- **DB 가 원래 담는 것과 분석자가 골라낸 것을 문장에서 구분한다.**
  "CTD 는 화학물질-유전자 연관을 담는다"는 DB 의 성질이고, "사람 유전자 행만 남겼다"는
  분석자의 선택이다. 뒤섞어 쓰면 선택이 DB 의 성질처럼 읽혀 추적이 끊긴다.
- 같은 논문을 인용한 DB 두 곳은 독립 근거 두 건이 아니다.
- **반례와 결측을 지지 근거와 나란히 쓴다.** 약한 연결(inferred)을 지우면 상위 조합이
  바뀌는지 `tables/sensitivity.csv` 로 확인하고 결과를 적는다.
- FAERS 결과가 분자 점수와 **맞지 않아도 그대로 보고한다.** 음성 결과는 결과다.
  맞추기 위해 기준을 바꾸지 않는다.
- **한계 절의 첫 항목은 가장 큰 한계다.** 이 연구에서는 '공통 노드 점수가
  상승작용을 예측하지 못한다'(AUC 0.50, 우연 수준)는 사실이다. 숫자와 함께 먼저 쓰고
  완곡하게 돌리지 않는다. 음성 결과를 성과처럼 쓰지 않는다.
- **한 DB 의존도는 노드 수가 아니라 점수 기여분으로 적는다**(`tables/ctd_dependence.csv`).
  노드 수 비중과 점수 비중이 다르면 둘 다 적는다.
- 자발 보고 자료로 발생률·인과를 주장하지 않는다. "reported more often than expected"
  까지만 쓴다.

---

# 6. 분량과 문체

- **20쪽 이하.** 표와 그림을 먼저 두고 본문은 해석 한두 문장만 쓴다.
- **문단은 3문장 이하.** 한 문장은 25단어 이하.
- **분량을 줄일 때는 표가 이미 보여주는 사실을 빼서 줄인다.** 문장에 절을 더 넣어
  뭉뚱그리지 않는다. 24단어 한 문장보다 12단어 두 문장이 낫다.
- 쪽 예산(상한). 넘으면 문장을 지우고 표·그림으로 옮긴다.

  | 절 | 쪽 |
  |---|---|
  | 1 Databases and what each answered | 1.5 |
  | 2 How the databases were joined | 2 |
  | 3 Results (3.1~3.7) | 6 |
  | 4 Extra analyses (psychiatric, inter-individual) | 1.5 |
  | 5 Attempts, mistakes and improvements | 2 |
  | 6 Limitations | 1.5 |
  | References | 1 |

- **표가 이미 보여주는 수치를 본문에서 되풀이하지 않는다.** 표를 가리키고 해석 한두
  문장만 쓴다. 채점 기준이 "글을 줄이고 시각화 자료와 표를 적절히 배치"이고, 같은
  점수면 분량이 적은 쪽에 가산점이 있다.

- **문단 분할은 두 번째 패스에서 강제한다.** 한 번에 쓰게 하면 분량·금지표현은 지켜도
  문단 분할은 자주 놓친다. 그래서 절을 쓴 뒤 같은 모델에게 **"줄바꿈만 넣어라, 단어와 수는
  바꾸지 마라"** 고 한 번 더 시킨다(`report/build_report.py` 의 `reflow`).
  돌아온 글의 문장 집합이 원문과 다르면 재작성으로 보고 **버린다.**
  두 번 시켜도 안 되면 문장 순서를 그대로 둔 채 세 문장마다 빈 줄을 넣는다(기계 분할).
- 확정 어조는 자료로 확인된 내용에만 쓴다.
- **금지 표현**: "significantly" (통계 검정 없이), "proves", "clearly demonstrates",
  "novel", "comprehensive", "robust", "crucial", "it is important to note",
  "delve", "leverage", "underscore".
- 숫자는 유효숫자 3자리까지. 백분율은 소수 1자리.
- **수는 항상 아라비아 숫자로 쓴다**(46, 222, 0.0112). 영어 단어로 풀어 쓰지 않는다.
  풀어 쓰게 두었더니 222 가 "twenty-two" 로 바뀌어 틀린 수가 보고서에 들어갔다.
- **물질 이름은 자료에서 한 글자씩 옮긴다.** 기억으로 쓰지 않는다.
  (alprazolam 을 "alprrazolam" 으로 적은 적이 있다. `check_report.py` 가 자동으로 잡는다.)
- **대상 물질을 고른 기준을 1절에 적는다.** 몇 종인지가 아니라 **어떤 규칙으로**
  걸렀는지를 순서대로 쓴다. 조합은 고르지 않았고 가능한 모든 쌍을 계산했다는 점도
  함께 적는다. 그래야 순위가 분석의 결과이지 미리 고른 대상이 아님이 드러난다.
- **점수 1위 조합과 최종 조합이 다르다는 것을 3.3절에서 숫자로 보인다.**
  1위 조합의 Omega 와 분류를 그대로 적어 "점수가 높다 = 위험하다" 로 읽히지 않게 한다.
  이것이 보고서의 핵심 결론이므로 돌려 말하지 않는다.
- **본문에 표·그림 번호를 쓰지 않는다.** 번호는 조판 단계에서 매겨지므로 글을 쓰는
  시점에는 알 수 없다. 추측해서 쓰면 "Table 3" 이 실제로는 Table 6 을 가리키게 된다.
  "아래 표", "아래 그림" 으로 쓰거나 사실만 적는다. 번호는 캡션이 달고 있다.
- 문장을 "This study..." 로 시작하지 않는다. 결과를 주어로 쓴다.
  좋은 예: "Codeine and oxycodone share 41 nodes, 12 of them from CTD."

---

# 7. 보고서 구조 (이 순서로 쓴다)

```
Title (한 줄, 결과를 말한다. "A study of ..." 금지)
Abstract        120단어 이하. 무엇을 했고 무엇이 나왔는지.
1 Databases and what each answered      표 1 + 2문장
2 How the databases were joined         그림 1 + 표 2 + 식별자 설명
3 Results
  3.1 AOP structure                     그림 2
  3.2 Breaking the tie                  그림 3
  3.3 Ranked pairs                      그림 4 + 표 3
  3.4 Validation against FAERS          그림 5 + 표 4
  3.5 Interaction type                  그림 6
  3.6 What the score actually measures  그림 8 + 표 5   <- 핵심 결론
  3.7 Final combinations                표 6           <- 필수 내용 3
4 Extra analyses                        그림 7 + 표 6
5 Attempts, mistakes and improvements   표 7
6 Limitations                           불릿 6개 이하
References                              저자·연도·URL
```

---

# 8. 출력과 완료 점검

- 보고서(DOCX)와 생성 스크립트를 `report/` 에 저장한다.
- **보고서 첫 쪽에 실제 작성에 쓴 모델명을 적는다.** 사람이 손으로 적지 않고
  `report/generation_log.json` 의 `model` 값을 읽어 넣는다. 모델을 바꾸면 표기도 따라간다.
- 마지막 답변에 **완료 점검표**를 붙인다. 필수 6개 각각이 보고서의 어느 절에 있는지,
  하지 않은 항목과 그 이유를 쓴다.
- `python skill/evidence-report/check_report.py report/report.docx` 를 실행해
  분량·금지표현·필수 절을 자동 점검하고, 결과를 답변에 붙인다.

---

# 9. 재현

같은 저장소로 다시 작성해도 다음이 유지되어야 한다.

1. 상위 후보 조합 (순위가 조금 달라도 같은 조합이 상위에 있어야 한다)
2. 근거 방향 (지지·반례의 방향)
3. 핵심 결론 (상호작용 판단과 유형 분류)
4. 필수 내용 6가지
5. 분량 20쪽 이하

달라지면 보고서 문장이 아니라 **이 파일의 규칙을 고쳐서** 다시 생성한다.
