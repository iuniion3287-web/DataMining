"""CTD (Comparative Toxicogenomics Database) — 문헌 큐레이션 기반 물질-유전자 / 물질-질환.

답하는 질문
  "문헌에서 이 물질과 상호작용이 보고된 인간 유전자는 무엇인가?"
  "이 물질과 직접 근거(marker/mechanism, therapeutic)로 연결된 질환은 무엇인가?"

연결 규칙
  조회 키는 CAS 번호를 우선하고, CAS가 없으면 INCB 일반명을 쓴다.
  CTD가 돌려준 ChemicalId(MeSH)를 기록해 어떤 레코드로 해석되었는지 추적한다.
  유전자는 Organism = Homo sapiens 인 행만 쓴다.
  질환은 DirectEvidence 가 있는 행(직접 근거)과 추론 행을 구분해 기록한다.

출력
  data/db_ctd_genes.csv
  data/db_ctd_diseases.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, q, read_csv, write_csv  # noqa: E402

BASE = "https://ctdbase.org/tools/batchQuery.go?inputType=chem&inputTerms={key}&report={rep}&format=json"


def main() -> None:
    subs = read_csv(DATA / "substances.csv")
    gene_rows, dis_rows = [], []

    for s in subs:
        key = (s["cas"] or "").strip() or s["incb_name"].strip()
        basis = "CAS" if (s["cas"] or "").strip() else "INCB generic name"

        g, ret = fetch(BASE.format(key=q(key), rep="genes_curated"), tag="ctd_gene", pause=0.6)
        rows = g if isinstance(g, list) else []
        human = [r for r in rows if str(r.get("Organism", "")).lower() == "homo sapiens"]
        for r in human:
            gene_rows.append({
                "ids_code": s["ids_code"], "incb_name": s["incb_name"],
                "query_key": key, "mapping_basis": basis,
                "ctd_chemical_id": r.get("ChemicalId", ""), "ctd_chemical_name": r.get("ChemicalName", ""),
                "gene_symbol": r.get("GeneSymbol", ""), "ncbi_gene_id": r.get("GeneId", ""),
                "organism": r.get("Organism", ""), "pubmed_ids": r.get("PubMedIds", ""),
                "link_type": "observed",
                "db": "CTD", "record_id": f"{r.get('ChemicalId','')}-{r.get('GeneId','')}",
                "source_url": f"https://ctdbase.org/detail.go?type=chem&acc={r.get('ChemicalId','')}",
                "retrieved": ret,
            })

        d, ret2 = fetch(BASE.format(key=q(key), rep="diseases_curated"), tag="ctd_dis", pause=0.6)
        drows = d if isinstance(d, list) else []
        for r in drows:
            dis_rows.append({
                "ids_code": s["ids_code"], "incb_name": s["incb_name"],
                "query_key": key, "mapping_basis": basis,
                "ctd_chemical_id": r.get("ChemicalID", "") or r.get("ChemicalId", ""),
                "disease_id": r.get("DiseaseID", ""), "disease_name": r.get("DiseaseName", ""),
                "disease_categories": r.get("DiseaseCategories", ""),
                "direct_evidence": r.get("DirectEvidence", ""),
                "evidence_kind": "direct" if r.get("DirectEvidence") else "inferred",
                "pubmed_ids": r.get("PubMedIDs", "") or r.get("PubMedIds", ""),
                "link_type": "observed" if r.get("DirectEvidence") else "inferred",
                "db": "CTD", "record_id": f"{r.get('ChemicalID','')}-{r.get('DiseaseID','')}",
                "source_url": f"https://ctdbase.org/detail.go?type=disease&acc={str(r.get('DiseaseID','')).replace('MESH:','')}",
                "retrieved": ret2,
            })

        ng = sum(1 for x in gene_rows if x["ids_code"] == s["ids_code"])
        nd = sum(1 for x in dis_rows if x["ids_code"] == s["ids_code"])
        print(f"  {s['incb_name']:20} key={key:14} genes={ng:5} diseases={nd:5}"
              + ("" if ng or nd else "   ! no CTD record"))

    write_csv(DATA / "db_ctd_genes.csv", gene_rows)
    write_csv(DATA / "db_ctd_diseases.csv", dis_rows)


if __name__ == "__main__":
    main()
