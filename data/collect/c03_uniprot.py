"""UniProt — 표적 식별자 표준화.

답하는 질문: "ChEMBL 표적 ID가 가리키는 단백질의 표준 accession과 유전자 심볼은 무엇인가?"

이 단계가 필요한 이유: ChEMBL은 표적을 CHEMBL### 로, CTD는 유전자를 심볼/NCBI ID로
기록한다. 두 DB를 합치려면 공통 식별자가 필요하고, UniProt accession -> gene symbol 이
그 다리다. 이름이 비슷하다는 이유로 합치지 않는다.

출력
  data/db_uniprot_targets.csv   ChEMBL 표적 -> UniProt accession -> gene symbol
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, read_csv, write_csv  # noqa: E402

CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/target/{tid}.json"
UNIPROT = ("https://rest.uniprot.org/uniprotkb/{acc}.json"
           "?fields=accession,id,protein_name,gene_names,organism_name")


def main() -> None:
    acts = read_csv(DATA / "db_chembl_activity.csv")
    tids = sorted({a["target_chembl_id"] for a in acts if a["target_chembl_id"]})
    print(f"  unique ChEMBL targets: {len(tids)}")

    rows = []
    for tid in tids:
        t, ret = fetch(CHEMBL.format(tid=tid), tag="chembl_target")
        if not t:
            continue
        ttype = t.get("target_type", "")
        org = t.get("organism", "")
        comps = t.get("target_components") or []
        # 단일 단백질 표적만 쓴다. 복합체/세포주 표적은 유전자 하나로 환원할 수 없다.
        if ttype != "SINGLE PROTEIN" or org != "Homo sapiens" or len(comps) != 1:
            rows.append({
                "target_chembl_id": tid, "target_pref_name": t.get("pref_name", ""),
                "target_type": ttype, "organism": org,
                "uniprot_accession": "", "gene_symbol": "", "protein_name": "",
                "kept": "no", "drop_reason": f"target_type={ttype}; components={len(comps)}; organism={org}",
                "db": "ChEMBL+UniProt", "record_id": tid,
                "source_url": f"https://www.ebi.ac.uk/chembl/target_report_card/{tid}/",
                "retrieved": ret,
            })
            continue

        acc = comps[0].get("accession", "")
        u, ret2 = fetch(UNIPROT.format(acc=acc), tag="uniprot")
        gene, pname = "", ""
        if u:
            try:
                gene = u["genes"][0]["geneName"]["value"]
            except Exception:  # noqa: BLE001
                gene = ""
            try:
                pname = u["proteinDescription"]["recommendedName"]["fullName"]["value"]
            except Exception:  # noqa: BLE001
                pname = t.get("pref_name", "")
        rows.append({
            "target_chembl_id": tid, "target_pref_name": t.get("pref_name", ""),
            "target_type": ttype, "organism": org,
            "uniprot_accession": acc, "gene_symbol": gene, "protein_name": pname,
            "kept": "yes" if gene else "no",
            "drop_reason": "" if gene else "no gene symbol in UniProt entry",
            "db": "ChEMBL+UniProt", "record_id": f"{tid}/{acc}",
            "source_url": f"https://www.uniprot.org/uniprotkb/{acc}/entry",
            "retrieved": ret2 or ret,
        })

    write_csv(DATA / "db_uniprot_targets.csv", rows)
    kept = [r for r in rows if r["kept"] == "yes"]
    print(f"  kept {len(kept)}/{len(rows)} targets as single human proteins "
          f"({len({r['gene_symbol'] for r in kept})} distinct genes)")


if __name__ == "__main__":
    main()
