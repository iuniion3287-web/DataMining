"""Solar Pro4 로 영문 보고서를 생성하고 DOCX 로 조판한다.

과제 요건: **최종 보고서를 쓰는 모델은 Solar Pro4 여야 한다.**
이 스크립트는 Upstage Chat Completions API 로 `solar-pro2` 계열 최신 모델을 호출한다.
모델명·프롬프트·생성 시각은 report/generation_log.json 에 남긴다.

문장을 고치고 싶으면 이 파일이 아니라 skill/evidence-report/SKILL.md 를 고친다.
이 스크립트는 다음만 한다.
  1. SKILL.md 와 experiment/tables/*.csv, data/literature.csv 를 읽어 **사실 묶음**을 만든다
  2. SKILL.md 를 그대로 지침으로 넣고 Solar Pro4 에 절 단위로 작성을 요청한다
  3. 돌아온 문장을 DOCX 로 조판하고 그림을 끼워 넣는다

실행:  python report/build_report.py          (.env 의 UPSTAGE_API_KEY 사용)
       python report/build_report.py --dry    (API 없이 사실 묶음만 출력)
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "data" / "collect"))
from _common import ENV  # noqa: E402

DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"
FIG, OUT = ROOT / "experiment" / "figures", ROOT / "report"
SKILL = ROOT / "skill" / "evidence-report" / "SKILL.md"

API_URL = "https://api.upstage.ai/v1/chat/completions"
# Upstage 문서의 현행 별칭. 응답에는 스냅샷 이름(solar-pro-4-260806)이 되돌아온다.
# 'solar-pro4' 는 같은 모델의 이전 표기이며 아직 동작한다.
MODEL = "solar-pro-4"
MAX_TOKENS = 3000
# Upstage 는 frequency_penalty 기본값이 1.1 이다(OpenAI 는 0). 보고서 문장이
# 같은 용어를 반복해야 하므로(용어 통일 규칙) 명시적으로 0 으로 둔다.
FREQUENCY_PENALTY = 0.0


def rd(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def table_md(rows: list[dict], cols: list[str], limit: int = 20) -> str:
    if not rows:
        return "(no rows)"
    # 없는 열 이름을 조용히 버리면 숫자가 보고서에서 통째로 사라진다. 반드시 알린다.
    missing = [c for c in cols if c not in rows[0]]
    if missing:
        print(f"\n  ! 사실 표에 없는 열 {missing} — 열 이름을 CSV 머리글과 맞춘다.", flush=True)
    cols = [c for c in cols if c in rows[0]]
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for r in rows[:limit]:
        out.append("| " + " | ".join(str(r.get(c, "")) for c in cols) + " |")
    if len(rows) > limit:
        out.append(f"({len(rows) - limit} more rows in the CSV)")
    return "\n".join(out)


def build_facts() -> dict[str, str]:
    """보고서가 쓸 수 있는 사실만 모은다. 여기 없는 수는 보고서에 넣지 못한다."""
    subs = rd(DATA / "substances.csv")
    nodes = rd(TAB / "node_summary.csv")
    pairs = rd(TAB / "pair_scores.csv")
    perm = rd(TAB / "pair_permutation.csv")
    ties = rd(TAB / "tie_analysis.csv")
    sens = rd(TAB / "sensitivity.csv")
    inter = rd(TAB / "faers_interaction.csv")
    val = rd(TAB / "validation_summary.csv")
    psy = rd(TAB / "extra_psychiatric.csv")
    pgx = rd(TAB / "extra_pharmacogenomic.csv")
    aops = rd(DATA / "db_aopwiki_aops.csv")
    lit = rd(DATA / "literature.csv")
    tot = rd(DATA / "db_faers_totals.csv")
    ident = rd(DATA / "db_pubchem_identity.csv")
    uni = rd(DATA / "db_uniprot_targets.csv")
    single = rd(DATA / "db_faers_single.csv")

    from collections import Counter
    g = Counter(s["group"] for s in subs)
    sig = [p for p in perm if p.get("q_value_BH") and float(p["q_value_BH"]) < 0.05]
    # SKILL.md 5절: 주 결과는 항경련제가 든 쌍을 **뺀** 부분집합으로 쓴다.
    # 전체 집합은 교란의 크기를 보이는 용도로만 쓴다.
    def _by_type(rows: list[dict], t: str) -> list[dict]:
        return [r for r in rows if r.get("interaction_type") == t]

    clean_inter = [r for r in inter if r.get("pair_has_antiseizure_drug") == "no"]
    ND = "additive / not distinguishable"
    syn, ant, nd = (_by_type(clean_inter, "synergy"), _by_type(clean_inter, "antagonism"),
                    _by_type(clean_inter, ND))
    syn_all, ant_all, nd_all = (_by_type(inter, "synergy"), _by_type(inter, "antagonism"),
                                _by_type(inter, ND))

    f = {}
    f["selection"] = (
        "How the 46 substances were chosen, in the order the rules were applied.\n"
        "1. Listed in the INCB Yellow List (1961 Single Convention) or Green List (1971 "
        "Convention), the two course-supplied lists of internationally controlled "
        "substances.\n"
        "2. A confirmed PubChem CID. Rows with no match, plant materials, mixtures and "
        "statistical codes were dropped, because a structure is needed to query the "
        "molecular databases.\n"
        "3. Three pharmacological groups were covered in comparable numbers so that "
        "same-group and cross-group pairs could both be formed: opioids acting at the mu "
        "opioid receptor (AOP 233/234), stimulants acting at monoamine transporters "
        "(AOP 223), and CNS depressants acting at GABA-A (AOP 10). The result was 14 "
        "opioids, 14 stimulants or hallucinogens and 18 depressants.\n"
        "4. Two rows the course material marked as structurally unconfirmed (Green PM 017, "
        "PT 002) were excluded.\n"
        "No pair was chosen. All 861 pairs that the 46 substances form were scored, so the "
        "ranking is an output of the analysis and not a selection made beforehand.")

    f["scope"] = (
        f"Substances analysed: {len(subs)} INCB-controlled substances "
        f"({g['OPIOID']} opioid, {g['STIMULANT']} stimulant/hallucinogen, "
        f"{g['DEPRESSANT']} CNS depressant), selected from the INCB Yellow List "
        f"(1961 Single Convention) and Green List (1971 Convention).\n"
        f"Adverse outcome studied: drug-induced seizure.\n"
        f"InChIKey cross-check against PubChem: "
        f"{sum(1 for r in ident if r['inchikey_match'] == 'match')}/{len(ident)} matched.\n"
        f"ChEMBL targets reduced to single human proteins: "
        f"{sum(1 for r in uni if r['kept'] == 'yes')}/{len(uni)}; the rest were protein "
        f"complexes, families or cell lines and were dropped with a recorded reason."
    )
    # 채점 1번: DB 이름 나열이 아니라 '어느 DB가 어느 질문에 답했는가'.
    inv = rd(TAB / "db_inventory.csv")
    f["db_inventory"] = (
        f"{len(inv)} public databases were used. Each answered a different question; "
        "six of them contributed nodes to the network, the others supplied substance "
        "identity, held-out validation or literature verification.\n"
        + table_md(inv, ["db", "question_answered", "role", "records"], 12) + "\n"
        "The 'records' column counts rows in the extracted files. It is not a count of "
        "targets, substances or findings, so do not describe it as one.\n"
        "Node counts for the six node-contributing databases:\n"
        + table_md(nodes, ["node_type", "source_db", "link_type", "rows",
                           "distinct_nodes", "substances_covered"], 10))
    f["aop_status"] = table_md(aops, ["aop_id", "title", "oecd_status", "evidence_tier",
                                      "citable"], 6)
    f["aop_network"] = (
        "AOP 233 and AOP 234 share events E1425 (mu opioid receptor agonism), "
        "E1426 (release of G proteins) and E1428 (analgesia), so they form an AOP network. "
        "AOP 10 and AOP 223 share no event: AOP-Wiki stores seizure as E613 "
        "'Occurrence, Epileptic seizure' in AOP 10 and as E1344 'Increased, seizure' in "
        "AOP 223. The two endpoints were joined by the analyst, not by the database."
    )
    f["ties"] = table_md(ties, ["db_set", "pairs_linked", "tie_rate_count_linked_only",
                                "tie_rate_idf_linked_only"], 8)
    f["top_pairs"] = table_md(pairs, ["rank", "name_a", "name_b", "group_pair",
                                      "shared_count", "shared_idf", "top_shared_nodes"], 15)
    f["permutation"] = (
        f"{len(sig)} of {len(perm)} pairs share more nodes than their own degree-preserving "
        f"null at Benjamini-Hochberg q<0.05. Null model: double-edge swap within node type, "
        f"preserving node document frequency, substance degree and node-type mix. "
        f"P-values come from a normal approximation to the null mean and standard deviation; "
        f"the empirical p-value floor with 100 permutations is 1/101.\n"
        + table_md(perm, ["rank", "name_a", "name_b", "observed_shared_idf", "null_mean",
                          "z_score", "q_value_BH"], 8))
    f["sensitivity"] = table_md(sens, ["variant", "what_changed", "spearman_rho",
                                       "top20_retained", "new_top_pair"], 10)
    if tot:
        f["faers_scope"] = (
            f"FAERS: {int(tot[0]['n_reports_total']):,} reports in total, "
            f"{int(tot[0]['n_reports_with_seizure_event']):,} with a seizure-type MedDRA term "
            f"({tot[0]['seizure_meddra_pts']}). "
            f"{sum(1 for s in single if s.get('usable') == 'yes')} of {len(single)} mapped "
            f"substances had at least one report."
        )
    # 열 이름은 validation_summary.csv 의 실제 머리글과 같아야 한다.
    # (예전에 없는 이름을 적어 두어 rho 와 p 가 표에서 조용히 빠졌다.)
    _prim = next((r for r in val
                  if r["analysis"] == "excluding antiseizure drugs"), {})
    prim_auc_syn = _prim.get("auc_idf", "")
    prim_auc_ant = _prim.get("auc_idf_antagonism", "")
    f["validation"] = (
        "Held-out validation. The shared-node score is built only from molecular "
        "databases; FAERS never enters it. 'spearman_rho_idf' correlates the score with "
        "the FAERS interaction signal Omega; 'auc_idf' is how well the score ranks the "
        "pairs classified as synergy above the rest, and 'auc_idf_antagonism' does the "
        "same for the pairs classified as antagonism.\n"
        + table_md(val, ["analysis", "subset", "n_pairs", "spearman_rho_idf", "p_idf",
                         "auc_idf", "auc_idf_antagonism", "n_synergy",
                         "n_antagonism"], 8) + "\n"
        "Both directions must be reported, and the contrast between them is the point. "
        f"On the primary 163 pairs the score ranks synergy at chance "
        f"(AUC {prim_auc_syn}) but ranks antagonism above chance (AUC {prim_auc_ant}). "
        "Write these in words, as 'the AUC for synergy' and 'the AUC for antagonism'. "
        "Never write a column name such as the ones in the table header. "
        "A single AUC for synergy alone would hide which way the score points. State "
        "both numbers; do not call the score predictive on the strength of the second.\n"
        "Read it in this order. On all 263 usable pairs the correlation is near zero "
        "(rho 0.0297, p 0.632). Removing the pairs that contain an antiseizure drug "
        "leaves 163 pairs and the correlation becomes negative (rho -0.1983, p 0.0112). "
        "The sign change is the result: the confounded set hid a negative association. "
        "The rows indented under that one are group-stratified subsets and are small; "
        "report them as underpowered rather than as separate findings.")
    f["interaction_counts"] = (
        "PRIMARY RESULT — pairs with at least 3 co-reported seizure cases and no antiseizure "
        f"drug ({len(syn) + len(ant) + len(nd)} pairs): {len(syn)} synergy, {len(ant)} "
        f"antagonism, {len(nd)} not distinguishable from independence.\n"
        "Secondary, shown only to size the confounding — the same counts before removing "
        f"pairs that contain an antiseizure drug ({len(syn_all) + len(ant_all) + len(nd_all)} "
        f"pairs): {len(syn_all)} synergy, {len(ant_all)} antagonism, {len(nd_all)} not "
        "distinguishable. Report the primary result first and label the second set as the "
        "confounded comparison."
    )
    clean = [r for r in inter if r.get("pair_has_antiseizure_drug") == "no"
             and r.get("usable") == "yes"]
    f["interaction_top"] = table_md(sorted(clean, key=lambda r: -float(r["omega"] or 0)),
                                    ["name_a", "name_b", "group_pair", "n_AB",
                                     "n_AB_event", "expected_E111", "omega",
                                     "omega_025", "omega_975", "interaction_type"], 12)
    mech = rd(TAB / "mechanism_analysis.csv")
    mtest = rd(TAB / "mechanism_test.csv")
    f["mechanism"] = (
        "Shared-node score measures mechanistic similarity, not synergy. Omega compares the "
        "observed count with a multiplicative-independence expectation, so two drugs acting "
        "through the same mechanism combine by dose addition and fall below that expectation.\n"
        + table_md(mech, ["group_pair", "same_mechanism_class", "n_pairs", "pct_synergy",
                          "pct_antagonism"], 8) + "\n"
        + table_md(mtest, ["outcome", "same_mechanism_n", "same_mechanism_pct",
                           "complementary_n", "complementary_pct",
                           "odds_ratio_same_vs_complementary", "fisher_p"], 4) + "\n"
        "External checks: the pairs classified as synergy include opioid plus CNS depressant "
        "combinations, which carry regulatory co-prescribing warnings. The antagonism list "
        "includes morphine with buprenorphine, where buprenorphine is a partial agonist that "
        "competitively antagonises full agonists at the mu opioid receptor.")
    # 과제 필수 내용 3: "최종적으로 찾아낸 조합"과 "왜 상승작용 가능성이 있는가".
    # 분자 점수(순위), FAERS 신호(Omega), 약물 대사 공유를 한 표에 모아 둔다.
    rank_of = {(r["name_a"], r["name_b"]): r for r in pairs}
    pgx_of = {(r["name_a"], r["name_b"]): r for r in pgx}

    def _look(d: dict, a: str, b: str) -> dict:
        return d.get((a, b)) or d.get((b, a)) or {}

    final_rows = []
    for r in sorted(syn, key=lambda x: -float(x["omega"] or 0)):
        ps = _look(rank_of, r["name_a"], r["name_b"])
        px = _look(pgx_of, r["name_a"], r["name_b"])
        final_rows.append({
            "pair": f"{r['name_a']} + {r['name_b']}",
            "group_pair": r["group_pair"],
            "omega": r["omega"], "omega_025": r["omega_025"],
            "n_AB_event": r["n_AB_event"],
            "shared_idf": ps.get("shared_idf", ""), "rank": ps.get("rank", ""),
            "shared_metabolic_enzymes": px.get("shared_metabolic_enzymes", "none"),
            "best_cpic_level": px.get("best_cpic_level", ""),
        })
    f["final_combinations"] = (
        f"Final combinations put forward: the {len(final_rows)} pairs classified as synergy "
        "in the primary set (>=3 co-reported seizure cases, no antiseizure drug). "
        "'rank' is the pair's position in the molecular shared-node ranking of 861 pairs, "
        "so a high rank number means the molecular score did NOT flag the pair.\n"
        + table_md(final_rows, ["pair", "group_pair", "omega", "omega_025", "n_AB_event",
                                "shared_idf", "rank", "shared_metabolic_enzymes",
                                "best_cpic_level"], 24) + "\n"
        "Why synergy is plausible for these pairs, in order of evidence strength:\n"
        "(1) Complementary mechanism. Opioid plus CNS-depressant pairs combine respiratory "
        "and central depression through different receptors, so the combined effect exceeds "
        "the multiplicative-independence expectation. These combinations carry regulatory "
        "co-prescribing warnings.\n"
        "(2) Shared metabolism. Where the table names a shared enzyme, both substances "
        "compete for the same polymorphic enzyme, so exposure to one can rise when the "
        "other is present. CPIC level A is the strongest evidence tier in that column.\n"
        "(3) Narrow credible interval with many co-reported events. A pair with hundreds of "
        "events and an interval well above 0 rests on more reports than a pair with a wide "
        "interval.\n"
        "State the limit: these are reporting-level signals, not incidence or causation, and "
        "a high molecular rank is not required for a pair to appear here.")

    # 점수 1위와 최종 조합이 다르다는 것이 이 연구의 결론이다. 숫자로 못 박는다.
    top = pairs[0] if pairs else {}
    top_f = next((r for r in inter
                  if {r["name_a"], r["name_b"]} == {top.get("name_a"), top.get("name_b")}), {})
    f["rank_vs_answer"] = (
        "The highest-scoring pair is not the answer, and saying so plainly is the point of "
        "this report. "
        f"{top.get('name_a','')} and {top.get('name_b','')} share "
        f"{top.get('shared_count','')} nodes, more than any other pair, and rank 1 of 861 "
        f"on the shared-node score ({top.get('shared_idf','')}). Both are opioids acting at "
        "the same receptor, which is why they share so much. In the held-out FAERS data the "
        f"same pair was co-reported {top_f.get('n_AB','')} times with "
        f"{top_f.get('n_AB_event','')} seizure events against an expected "
        f"{top_f.get('expected_E111','')}, giving an omega of {top_f.get('omega','')} with a "
        f"95% interval from {top_f.get('omega_025','')} to {top_f.get('omega_975','')}. The "
        f"interval lies below 0, so the pair is classified as "
        f"{top_f.get('interaction_type','')} and does not appear in the final synergy list. "
        "State this contrast directly: a high shared-node score means the two substances "
        "work through similar mechanisms, and similar mechanisms add by dose rather than "
        "multiply, so they fall below the independence expectation that omega uses.")

    # 숫자로 된 선택마다 근거를 밝힌다. 출처가 있으면 출처를, 없으면 값을 바꿔 본 결과를.
    thr = rd(TAB / "threshold_sensitivity.csv")
    f["thresholds"] = (
        "The variation results are SHOWN AS A TABLE; do not restate the rows.\n"
        "Every numeric cut-off in the join, and what justifies it. Three come from the "
        "source databases or from published method, and are cited. Three were chosen by the "
        "analyst with no external basis; for those the value was varied and the effect on "
        "the result is reported instead of a justification.\n"
        "| Cut-off | Value | Basis |\n|---|---|---|\n"
        "| Substance identity | InChIKey exact match | structure-based identifier; "
        "name matching is used only as a fallback and is marked inferred |\n"
        "| ChEMBL activity | pChEMBL >= 5.0 (10 uM) | pChEMBL as defined by ChEMBL (L8) |\n"
        "| STRING partners | combined score >= 0.700 | the 'high confidence' tier defined "
        "by STRING (L7) |\n"
        "| Node weighting | inverse document frequency | sparsity weighting from text "
        "retrieval (L9) |\n"
        "| Inferred-link weight | 0.5 | analyst choice, no external basis; varied below |\n"
        "| STRING partners per target | <= 25 | analyst choice, no external basis; "
        "varied below |\n"
        "| Minimum co-reports for typing | >= 3 | analyst choice, no external basis; "
        "varied below |\n"
        "| Species | Homo sapiens only (ChEMBL, CTD, Reactome, STRING) | the adverse "
        "outcome is human seizure |\n"
        "| Seizure definition | 8 MedDRA preferred terms | assembled by the analyst to "
        "approximate the convulsion term group; the list is in data/db_faers_event_terms.csv "
        "and is not a licensed Standardised MedDRA Query |\n\n"
        "Result of varying the three analyst-chosen values:\n"
        + table_md(thr, ["setting", "n_pairs_in_validation", "spearman_rho_vs_omega",
                         "p_vs_omega", "spearman_rho_vs_base_ranking", "top20_kept",
                         "top_pair"], 10) + "\n"
        "Across all 10 settings the correlation keeps its sign and stays below p 0.05, so "
        "the conclusion does not rest on any of the three. Raising the minimum co-report "
        "count strengthens the correlation (-0.2767 at 5, -0.3418 at 20) while reducing the "
        "number of pairs, which is what a real signal measured with less noise looks like. "
        "Top-20 membership is the part that moves: raising the inferred-link weight to 1.0 "
        "keeps only 12 of 20 pairs.")

    # 한 DB 의존도. 노드 수가 아니라 점수 기여분으로 봐야 한다.
    ctd = rd(TAB / "ctd_dependence.csv")
    bias = next((r for r in ctd if r["node_set"].startswith("literature-bias")), {})
    f["ctd_dependence"] = (
        "The three node sets are SHOWN AS A TABLE; do not restate the rows.\n"
        "Dependence on a single database. CTD supplies 1,723 of 2,472 distinct nodes "
        "(69.5%), which raises the question of whether one database carries the result. "
        "Node count is the wrong measure: most CTD genes attach to one substance only and "
        "can never become a shared node. Counted by contribution to the score, CTD supplies "
        "19.0% and STRING 53.9%.\n"
        + table_md([r for r in ctd if not r["node_set"].startswith("literature-bias")],
                   ["node_set", "spearman_rho_vs_omega", "p_vs_omega", "auc_synergy",
                    "spearman_rho_vs_full_ranking", "top20_shared_with_full",
                    "top_pair"], 3) + "\n"
        "Removing CTD leaves the main result unchanged (rho -0.2000, p 0.0105 against "
        "-0.1983, p 0.0112 with every node type) and keeps the same top pair. CTD on its "
        "own does not reproduce it (rho -0.1289, p 0.138) and changes the top pair. The "
        "result therefore does not come from CTD, but the top-20 membership does shift: "
        "15 of 20 pairs are kept without CTD.\n"
        "Literature bias was checked because CTD is built from co-mention in publications. "
        "A substance's CTD gene count does not track how often it appears in FAERS "
        f"(Spearman rho {bias.get('spearman_rho_vs_omega','0.099')}, p "
        f"{bias.get('p_vs_omega','0.576')}, 34 substances), so the node counts are not "
        "simply a measure of how much each substance has been studied or used.")

    # 한계마다 그것을 풀 방법을 짝지어 적는다. 한계만 적으면 독자가 다음에 무엇을
    # 해야 할지 알 수 없고, 한계를 알면서도 방치한 것처럼 읽힌다.
    # 이 표는 조판에서 표로 들어간다. 사실 묶음에는 행을 넣지 않는다.
    # 표를 markdown 으로 넘기면 모델이 그 행을 전부 산문으로 풀어 쓴다. 6절이
    # 분량 목표의 3배가 된 원인이 이것이었다.
    f["next_steps"] = (
        "SHOWN AS A TABLE in the report: each limitation, the step that would address it, "
        "and why it was not done here. Do not restate the rows. Write two sentences: that "
        f"every limitation carries a paired next step ({len(rd(ROOT / 'experiment' / 'next_steps.csv'))} "
        "of them), and that the cheapest one is adjusting for the number of co-reported "
        "drugs per report, because that count is already in the cached FAERS records.")

    # 가장 큰 한계를 한계 절이 빠뜨리고 있었다. 숫자와 함께 반드시 쓰게 한다.
    prim = next((r for r in val if r["analysis"] == "excluding antiseizure drugs"), {})
    f["no_prediction"] = (
        "The main limitation, to be stated first and plainly. The shared-node score does not "
        "predict which pairs FAERS classifies as synergy. On the primary set of "
        f"{prim.get('n_pairs','163')} pairs the AUC is {prim.get('auc_idf','0.5009')}, which "
        "is chance, and the Spearman correlation with Omega is "
        f"{prim.get('spearman_rho_idf','-0.1983')} (p {prim.get('p_idf','0.0112')}), which is "
        "weak and in the opposite direction to the starting hypothesis. The score is "
        "therefore not usable as a screening tool for dangerous combinations. What the work "
        "shows is why it fails: the score measures mechanistic similarity, and under a "
        "multiplicative-independence expectation similar mechanisms fall below rather than "
        "above that expectation. Do not describe the negative result as a success, and do "
        "not soften it.\n"
        "State the direction as well, because it is measured and it bounds the claim. The "
        f"same score ranks the pairs classified as antagonism at "
        f"{prim.get('auc_idf_antagonism','')}, above chance, on the same 163 pairs, and it "
        "stays above chance in all five pharmacological-group subsets while the synergy "
        "figure swings from 0.3048 to 0.8947 across them. So the score carries information "
        "about the direction of an interaction and not about its danger. This is a weaker "
        "claim than prediction, and it must be written as one: say what the score fails at "
        "first, and this second.")

    # 약점 보강 3: 유형 분류에 다중비교 보정이 없었다. 163쌍을 각각 95% 구간으로
    # 판정하면 참값이 모두 0이어도 기대 거짓양성이 8.2쌍 나온다.
    mult = rd(TAB / "multiplicity_summary.csv")
    mrows = rd(TAB / "interaction_multiplicity.csv")
    syn_keep = [r for r in mrows
                if r["type_uncorrected"] == "synergy" and r["type_BH"] == "synergy"]
    syn_lost = [r for r in mrows
                if r["type_uncorrected"] == "synergy" and r["type_BH"] != "synergy"]
    f["multiplicity"] = (
        "The correction counts are SHOWN AS A TABLE; do not restate the rows.\n"
        "Multiple comparisons. The permutation test was Benjamini-Hochberg corrected, but "
        "the interaction-type classification was not: each of 163 pairs was judged against "
        "its own 95% credible interval. If every true value were 0, about 8.2 pairs would "
        "fall outside their interval by chance. The classification was therefore repeated "
        "with two corrections. A posterior tail probability was computed for each pair from "
        "the Gamma posterior and corrected by Benjamini-Hochberg; a Bonferroni interval "
        "narrowing both tails to 0.025/163 was computed as the stricter alternative.\n"
        + table_md(mult, ["correction", "n_synergy", "n_antagonism",
                          "n_not_distinguishable", "odds_ratio", "fisher_p"], 3) + "\n"
        f"Of the {len(syn_keep) + len(syn_lost)} pairs classified as synergy without "
        f"correction, {len(syn_keep)} remain synergy after Benjamini-Hochberg and "
        f"{len(syn_lost)} fall out. The pairs that fall out are "
        + "; ".join(f"{r['name_a']} + {r['name_b']} (q {r['q_value_BH']})"
                    for r in syn_lost) + ". "
        "The mechanism result holds under all three: the odds ratio moves from 4.032 "
        "uncorrected to 3.81 under Benjamini-Hochberg and 5.151 under Bonferroni, with the "
        "Fisher p below 0.001 in every case. Report the corrected counts as the main result "
        "and say plainly how many pairs the correction removed.")

    # 약점 보강 1: AOP 가 결과에 기여하지 않던 문제. 닿는 방식을 등급으로 나눴다.
    reach = rd(TAB / "aop_reach.csv")
    ev_cov: dict[str, dict] = {}
    for r in reach:
        d = ev_cov.setdefault(r["event_id"], {"event": r["event_id"], "aop": r["aop_id"],
                                              "role": r["role"], "title": r["event_title"],
                                              "direct": 0, "one_step": 0, "lit": 0})
        d[r["reach_tier"]] += 1
    for d in ev_cov.values():
        d["substances"] = d["direct"] + d["one_step"] + d["lit"]
    f["aop_reach"] = (
        "How each substance reaches an AOP event. The first mapping connected a substance to "
        "an event only when one of the event's anchor genes was itself a ChEMBL target of "
        "that substance. Under that rule only 4 events connected and removing the AOP node "
        "type left the ranking unchanged (Spearman rho 1.0), so the AOP layer contributed "
        "nothing. Reach is now recorded in three tiers and the tier is always reported: "
        "'direct' is a ChEMBL target of the substance (observed); 'one_step' is a STRING "
        "neighbour of a substance target (inferred); 'lit' is a CTD literature association "
        "(inferred). Seven of the 7 mapped events now connect.\n"
        + table_md(sorted(ev_cov.values(), key=lambda r: -r["substances"]),
                   ["event", "aop", "role", "title", "substances", "direct", "one_step",
                    "lit"], 8))

    # 약점 보강 2: '같은 기전'을 약리군 라벨로만 판정하던 문제. 정의 셋으로 나눠 검정했다.
    mdefs = rd(TAB / "mechanism_definitions.csv")
    f["mechanism_definitions"] = (
        "Robustness of the mechanism result. The pharmacological class label is a coarse "
        "proxy for 'same mechanism', so the test was repeated under two further definitions "
        "that do not use the label: sharing at least one ChEMBL target, and sharing an AOP "
        "entry event. All three are computed on the same 163 pairs.\n"
        + table_md(mdefs, ["definition", "same_n", "same_antagonism_pct", "different_n",
                           "different_antagonism_pct", "odds_ratio_antagonism",
                           "fisher_p"], 4) + "\n"
        "All three definitions point the same way with p below 0.01, so the finding does not "
        "depend on the class label. The odds ratio is largest for the class label and smaller "
        "for the two molecular definitions, so the label overstates the effect size.\n"
        "One attempt failed and is reported as such: separating pairs that enter the same AOP "
        "through different anchor genes gave only 1 pair, because the 4 AOPs carry 13 anchor "
        "genes in total and substances reaching one event almost always reach the others. "
        "The AOP layer is too coarse for that comparison.")

    anti = rd(DATA / "map_antiseizure_indication.csv")
    f["confounding"] = (
        "Confounding by indication: "
        f"{sum(1 for r in anti if r['antiseizure_indication']=='yes')} of the substances have "
        "an approved antiseizure indication, so they are given to people who already have "
        "seizures. Their single-drug seizure reporting rate is high by indication, not by "
        "adverse effect (clobazam 30.6%, phenobarbital 19.4%, midazolam 10.3%). Pairs "
        "containing them are excluded from the primary analysis.\n"
        + table_md([r for r in anti if r["antiseizure_indication"] == "yes"],
                   ["incb_name", "role", "basis"], 8))
    # 추가 점수를 한 단계 깊게. 두 분석 모두 '합쳐 세면 뜻이 흐려지는' 문제가 있었다.
    psplit = rd(TAB / "extra_psych_split.csv")
    ptest = rd(TAB / "extra_psych_test.csv")
    pk = rd(TAB / "extra_pgx_kinds.csv")
    pcov = rd(TAB / "extra_pgx_coverage.csv")
    ptest2 = rd(TAB / "extra_pgx_test.csv")
    f["extra_deep"] = (
        "All three tables below are SHOWN AS TABLES in the report (psychiatric test, "
        "pharmacogene kinds, genotype-dependent pairs); do not restate their rows.\n"
        "Both extra analyses were counted at too coarse a grain at first, and splitting "
        "them changes what they mean.\n"
        "Psychiatric overlap. CTD records why a chemical is linked to a disease: "
        "'therapeutic' means the chemical treats it, 'marker/mechanism' means the chemical "
        "is associated with it. Counting them together puts two drugs that treat the same "
        "condition in the same cell as two drugs that cause it. This is the same confusion "
        "between indication and adverse effect that the antiseizure drugs produced in the "
        "main analysis. "
        f"Of {len(psplit)} pairs with any shared psychiatric disease, "
        f"{sum(1 for r in psplit if int(r['shared_therapeutic']) > 0)} share a disease they "
        f"both treat and "
        f"{sum(1 for r in psplit if int(r['shared_marker_mechanism']) > 0)} share one they "
        "are both associated with.\n"
        + table_md(ptest, ["grouping", "pairs_with", "pct_with", "pairs_without",
                           "pct_without", "odds_ratio", "fisher_p"], 2) + "\n"
        "Pairs that treat the same psychiatric condition are classified as synergy less "
        "often than pairs that do not, which is the direction the mechanism result "
        "predicts: drugs used for the same condition tend to work the same way. Neither "
        "comparison reaches p 0.05, so report the direction and the p value, not a claim.\n"
        "Inter-individual difference. A combination can vary between people for three "
        "different reasons, and the first version counted only one of them. Metabolism "
        "genes set how much drug remains, transporter genes set where it goes, and "
        "receptor genes set how strongly it acts. The receptor group is the largest and "
        "had been left out.\n"
        + table_md(
            [{"kind": k,
              "what_it_changes": {"metabolism": "how much drug remains",
                                  "transport": "where the drug goes",
                                  "response": "how strongly it acts"}[k],
              "genes": ", ".join(sorted({g for r in pk if r[f"shared_{k}"] != "-"
                                         for g in r[f"shared_{k}"].split(";")})),
              "pairs_sharing": sum(1 for r in pk if r[f"shared_{k}"] != "-")}
             for k in ("response", "metabolism", "transport")],
            ["kind", "what_it_changes", "genes", "pairs_sharing"], 3) + "\n"
        "Whether sharing a pharmacogene goes with the interaction type was tested rather "
        "than left open. " + (lambda r: (
            f"Of {r['pairs_with']} pairs that share one, {r['synergy_with']} are synergy "
            f"({r['pct_with']}%), against {r['synergy_without']} of {r['pairs_without']} "
            f"({r['pct_without']}%) among pairs that do not: odds ratio "
            f"{r['odds_ratio']}, Fisher p {r['fisher_p']}. No association is detected.")
        )(ptest2[0]) + " "
        f"Coverage is why that null reading is weak rather than strong: pharmacogene "
        f"records exist for {sum(1 for r in pcov if r['has_any'] == 'yes')} of {len(pcov)} "
        "substances, so a pair without a shared gene is often a pair without data. The "
        "blanks are missing values, not negatives, and the test cannot tell the two apart.")

    f["extra_psychiatric"] = table_md(psy, ["name_a", "name_b",
                                            "n_shared_psychiatric_diseases", "jaccard",
                                            "example_shared_diseases"], 8)
    f["extra_pharmacogenomic"] = table_md(
        [r for r in pgx if r.get("genotype_dependent_pair") == "yes"],
        ["name_a", "name_b", "shared_metabolic_enzymes", "best_cpic_level"], 10)
    f["attempts"] = (ROOT / "experiment" / "attempt_log.md").read_text(encoding="utf-8")
    f["literature"] = table_md(lit, ["ref_id", "authors", "year", "title", "container",
                                     "volume", "pages", "doi", "used_for"], 10)
    return f


SECTIONS = [
    ("abstract", "Abstract", 110,
     ["scope", "db_inventory", "aop_network", "permutation", "validation",
      "interaction_counts"]),
    ("s1", "1 Databases and what each answered", 130,
     ["scope", "selection", "db_inventory", "faers_scope"]),
    ("s2", "2 How the databases were joined", 140,
     ["db_inventory", "aop_network", "scope", "thresholds"]),
    ("s3a", "3.1 AOP structure and how substances reach it", 150,
     ["aop_status", "aop_network", "aop_reach"]),
    ("s3b", "3.2 Breaking the tie", 110, ["ties"]),
    ("s3c", "3.3 Ranked pairs", 110,
     ["top_pairs", "permutation", "sensitivity", "rank_vs_answer"]),
    ("s3d", "3.4 Validation against FAERS", 120, ["faers_scope", "validation"]),
    ("s3e", "3.5 Interaction type and multiple comparisons", 150,
     ["interaction_counts", "interaction_top", "multiplicity"]),
    ("s3f", "3.6 What the shared-node score actually measures", 150,
     ["mechanism", "mechanism_definitions", "interaction_counts"]),
    ("s3g", "3.7 Final combinations and why synergy is plausible", 120,
     ["final_combinations", "multiplicity"]),
    ("s4", "4 Extra analyses", 170, ["extra_deep", "extra_psychiatric"]),
    ("s6", "6 Limitations", 180,
     ["no_prediction", "ctd_dependence", "confounding", "next_steps"]),
]


def call_solar(system: str, user: str, api_key: str, retries: int = 3) -> str:
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
        "temperature": 0.2,
        "max_tokens": MAX_TOKENS,
        "frequency_penalty": FREQUENCY_PENALTY,
    }).encode("utf-8")
    req = urllib.request.Request(API_URL, data=body, headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    })
    last = None
    for i in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.loads(r.read().decode("utf-8"))
            return d["choices"][0]["message"]["content"].strip()
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}"
            if e.code in (401, 403):
                raise RuntimeError(f"Upstage API rejected the key — {last}") from e
            time.sleep(3 * (i + 1))
        except Exception as e:  # noqa: BLE001
            last = repr(e)
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"Upstage API failed after {retries} tries: {last}")


ECHO_PAT = re.compile(
    r"Spelled-out numbers found|Fix these problems|Reformat this section|"
    r"Translate (this|these) row|^Section '", re.M)


def strip_echo(txt: str, heading: str = "") -> str:
    """모델이 지시문이나 절 제목을 글 앞에 되돌려주는 일이 있다. 그 줄을 떼어낸다.

    한 번은 1절이 "Section '1 Databases...'. Spelled-out numbers found: 40, 14, ..."
    로 시작한 채 보고서에 그대로 실렸다. 교정 패스의 입력 문구가 출력에 섞인 것이다.

    절 제목도 같은 경우다. 조판 단계가 제목을 따로 달기 때문에, 본문이 제목으로
    시작하면 보고서에 제목이 두 번 찍힌다. 실제로 3.6 절에서 그렇게 나갔다.
    원인은 제목 제거를 첫 생성 직후 한 번만 했고, 그 뒤의 교정 패스(digitise,
    polish, reflow)가 제목을 다시 붙여도 다시 보지 않은 것이다. 풀어 쓴 수가
    새던 것과 같은 구조다. 그래서 heading 을 받아 교정 패스마다 함께 떼어낸다.
    """
    lines = txt.splitlines()
    wanted = set()
    if heading:
        h = heading.strip().lower()
        wanted = {h, h.rstrip("."), h.split(" ", 1)[-1], h.split(" ", 1)[-1].rstrip(".")}
    while lines:
        head = lines[0].strip()
        if not head:
            lines.pop(0)
            continue
        if ECHO_PAT.search(lines[0]):
            lines.pop(0)
            continue
        if wanted and head.lower().rstrip(".").lstrip("#").strip() in wanted:
            lines.pop(0)
            continue
        break
    return "\n".join(lines).strip()


def long_paragraphs(txt: str, limit: int = 3) -> int:
    """SKILL.md 6절의 '문단은 3문장 이하' 를 어긴 문단 수. check_report.py 와 같은 규칙."""
    import re as _re
    n = 0
    for p in txt.split("\n\n"):
        p = p.strip()
        if not p or len(p) <= 160:
            continue
        if len([s for s in _re.split(r"(?<=[.!?])\s+", p) if s.strip()]) > limit:
            n += 1
    return n


# 영어로 풀어 쓴 수. 이것을 허용했더니 222 가 'twenty-two' 로 바뀐 적이 있다.
# one~ten 은 'one of the pairs' 처럼 일상 표현으로 쓰이므로 막지 않는다.
_NUM_WORDS = (r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
              r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million")
_NUM_RE = re.compile(rf"\b(?:{_NUM_WORDS})\b", re.I)


def spelled_numbers(txt: str) -> list[str]:
    return sorted({m.group(0) for m in _NUM_RE.finditer(txt)})


# 모델에 맡기지 않고 확실하게 바꿀 수 있는 낱말들. eleven~ninety 는 수 말고 다른
# 뜻이 없으므로 기계적으로 바꿔도 글이 상하지 않는다(one~ten 은 애초에 검사 대상이
# 아니다). hundred·thousand·million 은 앞뒤 수와 묶여야 뜻이 정해지므로 남겨 두고,
# 남으면 점검에서 걸리게 한다.
_SIMPLE_NUMS = {
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
    "seventy": 70, "eighty": 80, "ninety": 90,
}
_ONES = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
         "six": 6, "seven": 7, "eight": 8, "nine": 9}
_COMPOUND_RE = re.compile(
    r"\b(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[- ]"
    r"(one|two|three|four|five|six|seven|eight|nine)\b", re.I)
_SIMPLE_RE = re.compile(rf"\b(?:{'|'.join(_SIMPLE_NUMS)})\b", re.I)


def digitise_mechanical(txt: str) -> str:
    """풀어 쓴 수를 숫자로 바꾼다. 모델을 부르지 않는다.

    교정 패스가 여럿이라 뒤 패스가 앞 패스의 결과를 되돌린다. 숫자 변환을 먼저
    돌려도 그 뒤의 다듬기나 다시 쓰기가 'Twelve public databases' 처럼 다시 풀어
    쓸 수 있고, 모델에게 고치라고 해도 듣지 않는 일이 있었다. 마지막에 글자만 보고
    기계적으로 바꾸면 그 되돌림이 남지 않는다.
    """
    # 큰 자릿수 낱말이 있으면 손대지 않는다. 'two hundred twenty-two' 의 뒷부분만
    # 바꾸면 'two hundred 22' 가 되어 값이 망가진다. 그런 글은 모델에 맡기고,
    # 그래도 남으면 점검에서 걸려 사람이 보게 둔다.
    if re.search(r"\b(hundred|thousand|million)\b", txt, re.I):
        return txt
    out = _COMPOUND_RE.sub(
        lambda m: str(_SIMPLE_NUMS[m.group(1).lower()] + _ONES[m.group(2).lower()]), txt)
    return _SIMPLE_RE.sub(lambda m: str(_SIMPLE_NUMS[m.group(0).lower()]), out)


def digitise(txt: str, heading: str, api_key: str, tries: int = 2) -> str:
    """영어로 풀어 쓴 수를 아라비아 숫자로 바꾼다. 다른 글자는 건드리지 않는다."""
    sysmsg = ("You rewrite English prose so that every number is written as digits. "
              "Replace spelled-out numbers with the digits they denote: "
              "'forty-six' -> '46', 'two hundred twenty-two' -> '222', "
              "'thirty-four of thirty-six' -> '34 of 36'. "
              "Change nothing else: no rewording, no reordering, no new or removed "
              "sentences, no change to any value. Output the prose only.")
    out = txt
    for _ in range(tries):
        bad = spelled_numbers(out)
        if not bad:
            return out
        cand = strip_echo(call_solar(
            sysmsg, f"Section '{heading}'. Spelled-out numbers found: "
                    f"{', '.join(bad)}.\n\n{out}", api_key), heading)
        if ECHO_PAT.search(cand):
            print("[숫자 변환 거부: 지시문이 섞였다]", end=" ")
            return out
        # 문단 수와 숫자가 아닌 글의 길이가 크게 달라지면 재작성으로 본다.
        if abs(len(cand.split()) - len(out.split())) > max(6, len(out.split()) * 0.15):
            print("[숫자 변환 거부: 글이 바뀌었다]", end=" ")
            return out
        out = cand
    if spelled_numbers(out):
        print(f"[풀어 쓴 수 남음: {', '.join(spelled_numbers(out))}]", end=" ")
    return out


def fix_style(txt: str, heading: str, api_key: str, known: set[str],
              tries: int = 2) -> str:
    """금지 표현과 물질명 오타를 고친다. 시도 기록표에만 있던 점검을 본문에도 쓴다.

    지침에 적어 두어도 모델이 가끔 어긴다. 'robust' 한 단어가 본문에 남은 적이 있다.
    사람이 보고서를 고치는 대신 같은 모델에게 그 자리만 고치게 한다.
    """
    out = txt
    for _ in range(tries):
        bad = style_problems(out, known)
        if not bad:
            return out
        cand = call_solar(
            "You revise English scientific prose. Keep every number, identifier, statistic "
            "and substance name exactly as written, except where the instruction says a "
            "name is misspelled. Keep the meaning and the sentence count. Return the prose "
            "only.",
            f"Section '{heading}'. Fix these problems: {'; '.join(bad)}. "
            "Replace each banned word with a plain word that carries the same meaning.\n\n"
            + out, api_key)
        cand = strip_echo(cand, heading)
        if ECHO_PAT.search(cand):
            print("[문체 교정 거부: 지시문이 섞였다]", end=" ")
            return out
        # 문장 수가 크게 달라지면 재작성으로 보고 버린다
        if abs(len(cand.split()) - len(out.split())) > max(8, len(out.split()) * 0.2):
            print("[문체 교정 거부: 글이 바뀌었다]", end=" ")
            return out
        out = cand
    if style_problems(out, known):
        print(f"[문체 교정 실패: {'; '.join(style_problems(out, known))}]", end=" ")
    return out


def long_sentences(txt: str, limit: int = 25) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+", txt)
            if len(s.split()) > limit]


def split_long(txt: str, heading: str, api_key: str, tries: int = 2) -> str:
    """25단어가 넘는 문장을 나눈다. 분량을 줄이면 모델이 문장을 뭉치는 경향이 있다.

    긴 문장은 읽기 어렵다. 말을 덜어내는 것이 아니라 **끊는 것**이므로 단어 수는
    거의 그대로여야 한다. 크게 달라지면 재작성으로 보고 버린다.
    """
    sysmsg = ("You split long English sentences into shorter ones. Keep every number, "
              "statistic, identifier and substance name exactly. Do not add, remove or "
              "reorder any fact. Do not merge sentences. Keep the paragraph breaks. "
              "No sentence may exceed 25 words. Return the prose only.")
    out = txt
    for _ in range(tries):
        bad = long_sentences(out)
        if not bad:
            return out
        cand = strip_echo(call_solar(
            sysmsg,
            f"Section '{heading}'. {len(bad)} sentences exceed 25 words. Split them.\n\n"
            + out, api_key), heading)
        if ECHO_PAT.search(cand) or abs(len(cand.split()) - len(out.split())) > max(
                10, len(out.split()) * 0.15):
            print("[문장 분할 거부: 글이 바뀌었다]", end=" ")
            return out
        out = cand
    return out


def _numbers(t: str) -> set[str]:
    """글에 든 수 토큰. 줄일 때 없던 수가 새로 생기지 않았는지 보는 데 쓴다."""
    return set(re.findall(r"\d+(?:\.\d+)?(?:e[+-]?\d+)?", t.lower()))


def polish(txt: str, heading: str, api_key: str, known: set[str],
           target: int = 0, tries: int = 5) -> str:
    """문장 길이·금지 표현·물질명 철자·분량을 **한 번에** 고친다.

    따로 돌리면 서로를 되돌린다. 문장을 끊으면 표현이 바뀌어 금지 표현이 다시
    들어오고, 금지 표현을 고치면 문장이 다시 길어졌다. 제약을 한 요청에 모아
    둘 다 만족하는 글을 받는다.

    **분량 규칙은 거부가 곧 포기이면 지켜지지 않는다.** 후보 하나가 나빴다는
    이유로 원문이 그대로 통과해, 목표를 1.95배 넘긴 절이 실린 적이 있다. 그래서
    거부한 뒤에도 남은 시도를 이어서 쓴다.

    **거부 기준의 바닥은 목표에 둔다.** 한때 단계 목표(원문의 78%)를 바닥으로
    삼았더니, 목표까지 제대로 줄인 후보가 바닥보다 짧다는 이유로 거부됐다.
    줄이는 것이 목적인 고리가 잘 줄인 후보를 버리면 수렴할 길이 없다.
    """
    sysmsg = ("You revise English scientific prose under five constraints at once. "
              "(1) No sentence may exceed 25 words; split long ones. "
              "(2) Do not use the listed banned words; replace each with a plain word. "
              "(3) Spell every substance name exactly as the instruction gives it. "
              "(4) Meet the word count the instruction gives, by cutting facts that a "
              "table already shows, never by merging sentences. "
              "(5) Write every number as digits, never spelled out in words. "
              "Keep every number, statistic and identifier unchanged. Do not add, remove "
              "or reorder any fact, and do not merge sentences. Return the prose only.")
    # 목표의 1.3배가 넘은 채로 두 패스를 지나면 '지워라'로는 안 줄어든다. 모델이
    # 같은 길이를 되돌려주며 버티기 때문이다. 그때는 지우라고 하지 말고 **목표
    # 길이로 다시 쓰라**고 한다. 길이를 맞춰 새로 쓰는 쪽을 이 모델이 더 잘한다.
    rewrite_sys = (
        "You rewrite one section of an English scientific report to a given length. "
        "Write at most the number of words the instruction gives. Keep the argument and "
        "the numbers that carry it; a reader finds the rest in the tables beside the "
        "text. Never introduce a number, substance name or claim that is not already in "
        "the text you are given. No sentence may exceed 25 words, no paragraph may "
        "exceed 3 sentences, and every number is written as digits. Return the prose "
        "only.")
    out = txt
    origin_nums = _numbers(txt)
    for attempt in range(tries):
        bad = style_problems(out, known)
        longs = long_sentences(out)
        spelled = spelled_numbers(out)
        n = len(out.split())
        over = target and n > target * 1.15
        if not bad and not longs and not over and not spelled:
            return out
        # 목표를 그대로 요구한다. 한 패스에 다 못 줄이면 다음 패스가 이어서 줄인다.
        # 단계 목표를 거부 기준의 바닥으로 쓰면 안 된다. 바닥이 목표보다 높아져,
        # 목표까지 제대로 줄인 후보가 '과하게 줄었다'로 거부된다.
        step = target
        what = []
        if bad:
            what.append("banned words or misspellings: " + "; ".join(bad))
        if longs:
            what.append(f"{len(longs)} sentences exceed 25 words")
        if over:
            what.append(f"the section is {n} words and must come down to {step} words, "
                        f"so DELETE roughly {n - step} words. Delete whole sentences that "
                        f"restate rows of the tables, and sentences that repeat a point "
                        f"already made. Never shorten by merging sentences or by packing "
                        f"more clauses into one. Keep the few numbers that carry the "
                        f"argument; a reader finds the rest in the tables. Returning the "
                        f"same length again is a failure")
        if spelled:
            what.append("numbers written as words: " + ", ".join(spelled)
                        + " (write them as digits)")
        # 두 패스를 지나도 1.3배 위에 있으면 '지워라'를 접고 '다시 써라'로 바꾼다.
        rewriting = attempt >= 2 and over and n > target * 1.3
        if rewriting:
            print(f"[{target}단어로 다시 쓰기]", end=" ")
            cand = strip_echo(call_solar(
                rewrite_sys,
                f"Rewrite the section '{heading}' in at most {target} words.\n\n" + out,
                api_key), heading)
        else:
            cand = strip_echo(call_solar(
                sysmsg, f"Section '{heading}'. Fix {' and '.join(what)}.\n\n" + out,
                api_key), heading)
        cn = len(cand.split())
        grew = cn > n * 1.05 + 8
        # 다시 쓰기는 길이를 맞추는 것이 목적이므로 목표보다 짧아도 받아들인다.
        shrank_too_far = cn < (target * 0.6 if rewriting else step * 0.8)
        # 줄이면서 없던 수를 지어내지 않았는지 본다. 수를 빼는 것은 규칙대로이고,
        # 새로 생긴 수는 환각이다.
        invented = _numbers(cand) - origin_nums
        if ECHO_PAT.search(cand) or grew or shrank_too_far or invented:
            why = ("절 제목이 섞였다" if ECHO_PAT.search(cand) else
                   f"{n}→{cn} 단어로 늘었다" if grew else
                   f"없던 수가 생겼다 {sorted(invented)[:3]}" if invented else
                   f"{n}→{cn} 단어로 과하게 줄었다")
            # 거부해도 포기하지 않는다. 남은 시도로 다시 요청한다.
            print(f"[다듬기 거부: {why}]", end=" ")
            continue
        out = cand
    rest = style_problems(out, known) + spelled_numbers(out)
    if rest:
        print(f"[다듬기 실패: {'; '.join(rest)}]", end=" ")
    if target and len(out.split()) > target * 1.15:
        print(f"[분량 미달성: {len(out.split())} 단어 / 목표 {target}]", end=" ")
    return out


def reflow(txt: str, heading: str, api_key: str, tries: int = 2) -> str:
    """문단을 3문장 이하로 다시 나눈다. **단어와 수는 한 글자도 바꾸지 않는다.**

    첫 생성에서 Solar 가 분량 규칙은 지키지만 문단 분할 규칙은 자주 놓친다.
    사람이 보고서를 손대는 대신, 같은 모델에게 '줄바꿈만 넣으라' 고 한 번 더 시킨다.
    문장 집합이 달라지면 재작성으로 보고 원문을 그대로 쓴다.
    """
    import re as _re

    def sents(t: str) -> list[str]:
        return [s.strip() for s in _re.split(r"(?<=[.!?])\s+", t) if s.strip()]

    sysmsg = ("You reformat English prose. You insert paragraph breaks and nothing else.\n"
              "HARD RULES:\n"
              "- Do not add, delete, reorder or reword a single word or number.\n"
              "- Output the same sentences in the same order.\n"
              "- Separate paragraphs with one blank line. At most 3 sentences per paragraph.\n"
              "- Output the prose only. No headings, no commentary.")
    before = sents(txt)
    out = txt
    for _ in range(tries):
        if long_paragraphs(out) == 0:
            return out
        cand = call_solar(sysmsg,
                          f"Reformat this section ('{heading}') into paragraphs of at most "
                          f"3 sentences. Change no words.\n\n{out}", api_key)
        cand = strip_echo(cand, heading)
        if sents(cand) != before:      # 내용이 바뀌었으면 쓰지 않고 기계 분할로 간다
            print("[reflow 거부: 문장이 바뀌었다]", end=" ")
            out = txt
            break
        out = cand
    if long_paragraphs(out) == 0:
        return out
    # 모델이 끝내 못 나누면 기계적으로 나눈다. 문장 순서와 글자는 그대로이고
    # 빈 줄만 넣으므로 내용이 바뀌지 않는다.
    print("[reflow 기계 분할]", end=" ")
    fixed = []
    for p in out.split("\n\n"):
        s = sents(p.strip())
        fixed += [" ".join(s[i:i + 3]) for i in range(0, len(s), 3)] if s else []
    return "\n\n".join(fixed)


ATTEMPT_COLS = ["n", "theme", "problem", "learned", "fix", "count", "status"]

# check_report.py 의 금지 표현과 같은 목록. 시도 기록표를 영문으로 옮길 때도
# 본문과 같은 문체 규칙을 적용해야 한다. 예전에는 번역된 표만 검사를 빠져나가
# 'robust' 가 보고서에 들어갔다.
BANNED_WORDS = [
    "significantly", "proves", "clearly demonstrates", "novel", "comprehensive",
    "robust", "crucial", "it is important to note", "delve", "leverage",
    "underscore", "cutting-edge", "state-of-the-art", "paradigm", "holistic",
    "seamless", "unprecedented", "game-chang", "pivotal", "myriad",
]


def _known_substances() -> set[str]:
    out: set[str] = set()
    for r in rd(DATA / "substances.csv"):
        for c in ("incb_name", "faers_generic_name"):
            v = (r.get(c) or "").strip().lower()
            if v.isalpha() and len(v) >= 6:
                out.add(v)
    return out


def style_problems(text: str, known: set[str]) -> list[str]:
    """금지 표현과 물질명 오타를 찾는다. check_report.py 와 같은 규칙이다."""
    import difflib
    low = text.lower()
    bad = [w for w in BANNED_WORDS if w in low]
    for w in sorted({m.lower() for m in re.findall(r"[A-Za-z]{6,}", text)} - known):
        near = difflib.get_close_matches(w, known, n=1, cutoff=0.9)
        if near and near[0] != w:
            bad.append(f"{w} (should be {near[0]})")
    return bad


def parse_attempt_log(md: str) -> list[dict]:
    """attempt_log.md 의 표를 읽는다. 작업 기록은 한국어로 둔다(과제 허용)."""
    rows = []
    for line in md.splitlines():
        if not line.startswith("| ") or "---" in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= len(ATTEMPT_COLS) and cells[0].isdigit():
            rows.append(dict(zip(ATTEMPT_COLS, cells[:len(ATTEMPT_COLS)])))
    return rows


def translate_attempts(rows: list[dict], api_key: str) -> list[dict]:
    """시도 기록표를 영문으로 옮긴다.

    보고서는 **영문이어야 한다.** 작업 기록은 한국어로 쓰는 편이 정확하므로,
    원본은 한국어로 두고 보고서에 들어갈 때만 같은 모델이 옮긴다.
    사람이 보고서를 손대지 않는다는 규칙은 그대로 지켜진다.
    행 수나 번호가 달라지면 번역을 버리고 그 행은 그대로 둔다.
    """
    # 번역할 것은 글이 든 칸뿐이다. 번호·건수·상태는 모델에 보내지 않고 여기서 옮긴다.
    # 모델에게 알려 준 열 이름이 ATTEMPT_COLS 와 달랐던 탓에 값이 한 칸씩 밀려,
    # 건수 칸에 '완료' 가 들어가고 보고서에 한글 2자가 남은 적이 있다. 보낼 열을
    # ATTEMPT_COLS 에서 만들면 두 목록이 어긋날 수 없다.
    TEXT_COLS = [c for c in ATTEMPT_COLS if c not in ("n", "count", "status")]
    # 상태 값은 정해진 몇 가지뿐이므로 모델에 맡기지 않고 여기서 옮긴다. 다만
    # 목록에 없는 값이 오면 한글이 그대로 보고서에 실린다. 실제로 '미완·예정' 이
    # 목록에 없어 한글 4자가 남은 적이 있다. 그래서 모르는 값은 그냥 두지 않고
    # 멈춘다. 기록에 새 상태를 쓰려면 이 표에 함께 적는다.
    STATUS_EN = {"완료": "done", "예정": "planned",
                 "미완·예정": "not done, planned",
                 "미완(한계로 기록)": "not done, recorded as a limitation"}

    def status_en(v: str) -> str:
        v = (v or "").strip()
        if not v or not _re.search(r"[가-힣]", v):
            return v
        if v not in STATUS_EN:
            raise SystemExit(
                f"시도 기록의 상태 값 '{v}' 가 STATUS_EN 에 없다. "
                "보고서에 한글이 실리므로 멈춘다. build_report.py 의 표에 추가한다.")
        return STATUS_EN[v]
    keys = ", ".join(f'"{c}": ...' for c in TEXT_COLS)
    sysmsg = ("You translate a Korean engineering log into English. "
              "Translate each cell. Keep every number, identifier, file path, p-value, "
              "statistic and English term exactly as written. Do not summarise, merge or "
              "drop a cell. "
              f"Return JSON only: {{\"rows\": [{{{keys}}}]}}")
    import re as _re

    known = _known_substances()

    def korean(s: str) -> int:
        # 역따옴표 안은 파일명·식별자이므로 번역 대상이 아니다.
        return len(_re.findall(r"[가-힣]", _re.sub(r"`[^`]*`", "", s)))

    out: list[dict] = []
    # 한 행씩 보낸다. 묶어 보내면 한 행이라도 틀릴 때 묶음 전체를 버리게 된다.
    for r in rows:
        # 번역하지 않는 칸은 원본에서 그대로 가져온다. 모델이 건드릴 수 없다.
        kept = {"n": r["n"], "count": r.get("count", ""),
                "status": status_en(r.get("status", ""))}
        best = {**r, **kept}
        for _ in range(2):
            txt = call_solar(sysmsg, "Translate these cells.\n" + json.dumps(
                {"rows": [{c: r.get(c, "") for c in TEXT_COLS}]},
                ensure_ascii=False), api_key)
            try:
                got = json.loads(txt[txt.index("{"):txt.rindex("}") + 1])["rows"][0]
            except Exception:  # noqa: BLE001
                continue
            if not all(str(got.get(c, "")).strip() for c in TEXT_COLS):
                continue          # 빈 칸이 생기면 번역이 아니라 요약이다
            cand = {**kept, **{c: str(got.get(c, "")) for c in TEXT_COLS}}
            if korean(json.dumps(cand, ensure_ascii=False)) == 0:
                best = cand
                break
            best = cand            # 한글이 남았으면 한 번 더 시킨다
        if korean(json.dumps(best, ensure_ascii=False)):
            # 행 단위로 실패하면 칸 단위로 다시 시킨다. 칸 하나는 문장 몇 개뿐이라
            # 따옴표나 강조 표시 때문에 JSON 이 깨질 일이 적다.
            cell_sys = ("Translate this Korean engineering note into English. "
                        "Keep every number, identifier, file path and English term exactly. "
                        "Return the English text only, with no quotes around it.")
            fixed = dict(best)
            for c in TEXT_COLS:
                if korean(fixed.get(c, "")):
                    fixed[c] = call_solar(cell_sys, fixed[c], api_key).strip().strip('"')
            fixed.update(kept)
            best = fixed
            print(f"[{r['n']}번 칸 단위 번역{' 실패' if korean(json.dumps(best, ensure_ascii=False)) else ''}]",
                  end=" ")
        # 번역된 칸도 본문과 같은 문체 규칙을 지켜야 한다.
        for c in TEXT_COLS:
            for _ in range(2):
                bad = style_problems(best.get(c, ""), known)
                if not bad:
                    break
                best[c] = call_solar(
                    "You rewrite one sentence of an English engineering note. "
                    "Keep every number, identifier, file path and statistic exactly. "
                    "Keep the meaning. Return the text only.",
                    f"Fix these problems: {'; '.join(bad)}. "
                    "Replace each banned word with a plain word and spell every substance "
                    f"name correctly.\n\n{best[c]}", api_key).strip().strip('"')
            if style_problems(best.get(c, ""), known):
                print(f"[{r['n']}번 {c} 문체 교정 실패]", end=" ")
        out.append(best)
    return out


def main() -> int:
    global MODEL
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="API 없이 사실 묶음만 출력")
    # 과제 공지(12/10): Solar Mini 4.5 로 작성해도 된다. 모델을 바꿔 돌려 보고
    # 지침 준수가 어떻게 달라지는지 비교할 수 있게 둔다.
    ap.add_argument("--model", default=MODEL, help="예: solar-mini-4-5")
    ap.add_argument("--tag", default="", help="산출물 이름 뒤에 붙일 꼬리표 (예: _mini)")
    ap.add_argument("--overwrite", action="store_true",
                    help="제출본 자체를 덮어쓴다. 규칙을 고쳐 제출본을 바꿀 때만 쓴다")
    a = ap.parse_args()
    MODEL = a.model

    # 보고서를 다시 만드는 것은 정상이다. 스킬이 자료에서 보고서를 만들어 낸다는 것이
    # 이 저장소가 보여야 할 것이므로, 다시 만들어 보는 길을 막으면 보여 줄 것이 없다.
    #
    # 다만 제출본을 덮지는 않는다. 문장은 모델이 생성하므로 다시 만들면 글이 달라지고,
    # 제출한 파일과 저장소의 파일이 다른 것이 된다. 그래서 제출본이 이미 있으면
    # 새로 만든 것을 report{tag}_rebuild.docx 로 따로 둔다. 둘을 나란히 두면
    # SKILL.md 9절의 재현 기준(상위 조합·근거 방향·핵심 결론이 유지되는가)을
    # 그대로 대조할 수 있다. 제출본을 정말 바꿀 때만 --overwrite 를 쓴다.
    tag = a.tag
    submitted = OUT / f"report{tag}.docx"
    if submitted.exists() and not a.overwrite and not a.dry:
        tag = f"{tag}_rebuild"
        print(f"제출본이 이미 있다: {submitted.name}")
        print(f"  덮지 않는다. 새로 만드는 것은 report{tag}.docx 로 둔다.")
        print(f"  다 만든 뒤 두 파일을 대조한다. 기준은 SKILL.md 9절에 있다.")
        print(f"  제출본 자체를 바꾸려면: --overwrite")

    facts = build_facts()
    skill = SKILL.read_text(encoding="utf-8")

    if a.dry:
        p = OUT / "facts_dump.md"
        p.write_text("\n\n".join(f"## {k}\n{v}" for k, v in facts.items()), encoding="utf-8")
        print(f"wrote {p} ({p.stat().st_size:,} bytes)")
        for k, v in facts.items():
            print(f"  {k:24} {len(v):6} chars")
        return 0

    known_subs = _known_substances()
    key = ENV.get("UPSTAGE_API_KEY", "")
    if not key:
        print("UPSTAGE_API_KEY 가 없다. .env.example 을 보고 .env 에 넣는다.")
        print("키 없이 사실 묶음만 보려면: python report/build_report.py --dry")
        return 1

    system = (
        "You write a scientific report in English. You are given a style guide and a set of "
        "verified facts. Obey the style guide exactly.\n\n"
        "HARD RULES:\n"
        "- Use ONLY numbers that appear in the facts. Never invent a number, a p-value, a "
        "substance name or a citation.\n"
        "- Never write a column name, field name or file name from the facts. Those are "
        "identifiers for the build, not words for a reader. Write what the column means: "
        "'the AUC for antagonism', not the header above that number.\n"
        "- Write plain English prose. No markdown headings, no bullet lists unless asked, "
        "no bold.\n"
        "- Paragraphs of at most 3 sentences. Sentences of at most 25 words.\n"
        "- To meet the word target, DROP facts that the tables already show and keep the "
        "interpretation. Never meet it by packing more clauses into one sentence. Short "
        "sentences are the goal, not a side effect: prefer two 12-word sentences to one "
        "24-word sentence.\n"
        "- Do not use these words: significantly, proves, clearly demonstrates, novel, "
        "comprehensive, robust, crucial, it is important to note, delve, leverage, "
        "underscore, pivotal, myriad.\n"
        "- Do not start a sentence with 'This study'.\n"
        "- Write every number as digits (46, 222, 0.0112), never spelled out in words. "
        "This applies to every number, including counts such as '34 of 36'. "
        "Spelling them out has turned 222 into 'twenty-two'.\n"
        "- Copy every substance name letter for letter from the facts. Check each name "
        "before writing it; 'alprazolam' has been mistyped as 'alprrazolam'.\n"
        "- EVERY markdown table inside the facts is ALSO printed as a real table in the "
        "report. Never restate its rows in prose: that doubles the length and tells the "
        "reader nothing the table does not already show. Give the one or two numbers the "
        "argument turns on, then say what the table means. If a fact block says SHOWN AS A "
        "TABLE, write interpretation only.\n"
        "- Tables and figures are inserted separately and NUMBERED BY THE BUILD SCRIPT, "
        "not by you. Never write 'Table 3', 'Figure 5' or any numbered reference: you "
        "cannot know the number and every such reference has come out wrong. Write 'the "
        "table below', 'the figure below', or simply state the fact. Do not reproduce the "
        "table contents as prose.\n"
        "- Report negative or inconclusive results as they are.\n"
        "- A fact block may end with a note like '(12 more rows in the CSV)'. That is "
        "bookkeeping about the file, not a finding. Never write a sentence about it.\n"
        "- When a fact block marks one result PRIMARY and another as the confounded "
        "comparison, lead with the primary one and label the other as such.\n\n"
        "=== STYLE GUIDE (SKILL.md) ===\n" + skill
    )

    log = {"model": MODEL, "endpoint": API_URL, "generated": date.today().isoformat(),
           "temperature": 0.2, "frequency_penalty": FREQUENCY_PENALTY,
           "max_tokens": MAX_TOKENS, "sections": []}
    written: dict[str, str] = {}
    for key_name, heading, words, needed in SECTIONS:
        ctx = "\n\n".join(f"### {n}\n{facts.get(n, '(not available)')}" for n in needed)
        user = (f"Write the section '{heading}' of the report.\n"
                f"Target length: about {words} words. Do not exceed it.\n"
                f"Write prose only — the tables and figures are placed by the build script.\n\n"
                f"=== FACTS YOU MAY USE ===\n{ctx}")
        print(f"  {MODEL} -> {heading} ...", end=" ", flush=True)
        txt = call_solar(system, user, key)
        # 절 제목 제거는 strip_echo 가 맡는다. 교정 패스마다 다시 돌므로
        # 뒤 패스가 제목을 되붙여도 남지 않는다.
        txt = strip_echo(txt, heading)
        before_num = spelled_numbers(txt)
        txt = digitise(txt, heading, key)      # 수를 먼저 고치고
        # 분량·문장 길이·금지 표현·철자를 한 요청에 모아 고친다.
        # 따로 돌리면 줄이기와 문장 끊기가 서로를 되돌린다.
        txt = polish(txt, heading, key, known_subs, target=words)
        before_long = long_paragraphs(txt)
        txt = reflow(txt, heading, key)        # 그 다음 문단을 나눈다
        txt = strip_echo(txt, heading)         # 마지막으로 한 번 더 본다
        # 교정 패스들이 수를 다시 풀어 쓴 것을 마지막에 기계적으로 되돌린다.
        # 모델에게 맡기면 듣지 않는 일이 있어 'Twelve' 가 제출 직전까지 남았다.
        txt = digitise_mechanical(txt)
        written[key_name] = txt
        log["sections"].append({"section": heading, "target_words": words,
                                "returned_words": len(txt.split()),
                                "long_paragraphs_before_reflow": before_long,
                                "long_paragraphs_after_reflow": long_paragraphs(txt),
                                "spelled_numbers_before": before_num,
                                "spelled_numbers_after": spelled_numbers(txt),
                                "long_sentences_after": len(long_sentences(txt)),
                                "facts_used": needed})
        print(f"{len(txt.split())} words  (long paras {before_long} -> "
              f"{long_paragraphs(txt)})")

    # 시도 기록표는 한국어로 쓰고 보고서에 넣을 때만 영문으로 옮긴다.
    # 전체 로그(61건)는 저장소에 두고, 보고서에는 주제별 요약을 싣는다.
    src = parse_attempt_log(
        (ROOT / "experiment" / "attempt_summary.md").read_text(encoding="utf-8"))
    print(f"  {MODEL} -> attempt log ({len(src)} rows) ...", end=" ", flush=True)
    attempts_en = translate_attempts(src, key)
    written["attempts_table"] = json.dumps(attempts_en, ensure_ascii=False)
    import re as _re
    left = len(_re.findall(r"[가-힣]", json.dumps(attempts_en, ensure_ascii=False)))
    log["attempt_rows"] = {"source": len(src), "translated": len(attempts_en),
                           "korean_chars_left": left}
    print(f"{len(attempts_en)} rows, 한글 {left}자 남음")

    (OUT / f"sections{tag}.json").write_text(json.dumps(written, ensure_ascii=False, indent=2),
                                       encoding="utf-8")
    (OUT / f"generation_log{tag}.json").write_text(json.dumps(log, ensure_ascii=False, indent=2),
                                             encoding="utf-8")
    print(f"  wrote report/sections{tag}.json and report/generation_log{tag}.json")

    from typeset import typeset          # noqa: E402
    typeset(written, facts, OUT / f"report{tag}.docx", log)

    if tag != a.tag:
        print()
        print(f"제출본은 report{a.tag}.docx 그대로다. 새로 만든 것은 report{tag}.docx 다.")
        print(f"  대조: python skill/evidence-report/check_report.py report/report{tag}.docx")
        print(f"  재현 기준은 SKILL.md 9절. 글은 달라도 상위 조합·근거 방향·핵심 결론이")
        print(f"  유지되면 재현된 것이다.")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main())
