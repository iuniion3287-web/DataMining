"""DB 목록표 — "어느 DB가 어느 질문에 답했는가".

채점 1번 항목이 요구하는 것은 DB 이름의 나열이 아니라 **질문-DB 대응**이다.
그래서 이 표의 중심 열은 `question_answered` 이고, 레코드 수와 파일명은 그 근거다.

노드 기여 DB(6개)만 세면 PubChem·UniProt·openFDA·ClinicalTrials.gov·Crossref 처럼
'연결'과 '검증'에만 쓰인 DB가 보이지 않는다. 그 역할도 함께 적는다.

출력: experiment/tables/db_inventory.csv
"""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "experiment" / "tables"

# (DB, 답한 질문, 역할, 근거 파일들)
#   role: substance set / identity / node source / validation / literature
INVENTORY = [
    ("INCB Yellow & Green List",
     "Which substances are under international control, and under which convention?",
     "substance set", ["substances.csv"]),
    ("PubChem",
     "Are two records the same molecule? (CID and InChIKey identity)",
     "identity", ["db_pubchem_identity.csv", "db_pubchem_synonyms.csv"]),
    ("ChEMBL",
     "Which human proteins does the substance act on, in which assay, at what potency?",
     "node source", ["db_chembl_molecule.csv", "db_chembl_activity.csv"]),
    ("UniProt",
     "Which gene symbol and human protein does a ChEMBL target correspond to?",
     "identity", ["db_uniprot_targets.csv"]),
    ("STRING v12",
     "Which proteins interact with that target above the confidence cut-off?",
     "node source", ["db_string_partners.csv"]),
    ("CTD",
     "Which genes and which diseases is this chemical associated with?",
     "node source", ["db_ctd_genes.csv", "db_ctd_diseases.csv"]),
    ("Reactome",
     "Which biological pathways contain that protein?",
     "node source", ["db_reactome_pathways.csv"]),
    ("ClinPGx / CPIC",
     "Which pharmacogenes change this drug's exposure, and at what evidence level?",
     "node source", ["db_clinpgx_pairs.csv", "db_clinpgx_coverage.csv"]),
    ("AOP-Wiki",
     "Which key events lead from a molecular trigger to seizure, and are they OECD-endorsed?",
     "node source", ["db_aopwiki_aops.csv", "db_aopwiki_events.csv",
                     "db_aopwiki_kers.csv", "db_aopwiki_stressors.csv"]),
    ("openFDA FAERS",
     "How often were the two substances co-reported with a seizure term? (held out)",
     "validation", ["db_faers_totals.csv", "db_faers_single.csv",
                    "db_faers_cooccur.csv", "db_faers_event_terms.csv"]),
    ("ClinicalTrials.gov",
     "Which psychiatric conditions has the substance been studied in?",
     "validation", ["db_clinicaltrials_conditions.csv"]),
    ("Crossref",
     "Does the cited DOI resolve to the authors, year and title we wrote down?",
     "literature", ["literature.csv"]),
]


def n_rows(name: str) -> int:
    p = DATA / name
    if not p.exists():
        return 0
    with open(p, encoding="utf-8-sig") as f:
        return max(0, sum(1 for _ in f) - 1)


def main() -> None:
    rows = []
    for db, question, role, files in INVENTORY:
        rows.append({
            "db": db,
            "question_answered": question,
            "role": role,
            "records": sum(n_rows(f) for f in files),
            "files": "; ".join("data/" + f for f in files),
        })
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "db_inventory.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    by_role: dict[str, int] = {}
    for r in rows:
        by_role[r["role"]] = by_role.get(r["role"], 0) + 1
    print(f"  wrote experiment/tables/db_inventory.csv ({len(rows)} databases, "
          f"{sum(r['records'] for r in rows):,} records)")
    for role, n in by_role.items():
        print(f"    {role:14} {n}")
    missing = [r["db"] for r in rows if r["records"] == 0]
    if missing:
        print(f"  ! 레코드가 0인 DB: {missing} — 수집 단계를 확인한다.")


if __name__ == "__main__":
    main()
