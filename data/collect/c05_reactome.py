"""Reactome — 표적 단백질이 속한 생물학적 경로.

답하는 질문: "이 물질의 표적들은 어떤 경로에 모이는가?
             서로 다른 물질의 표적이 같은 경로에서 만나는가?"

경로는 유전자보다 거칠지만, 표적이 하나도 겹치지 않는 두 물질이 같은 경로에서
만나는 경우를 잡아낸다. 공통 노드 점수에 경로 노드를 따로 넣는 이유다.

출력
  data/db_reactome_pathways.csv   UniProt accession -> Reactome pathway
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, read_csv, write_csv  # noqa: E402

URL = "https://reactome.org/ContentService/data/mapping/UniProt/{acc}/pathways?species=9606"


def main() -> None:
    targets = [t for t in read_csv(DATA / "db_uniprot_targets.csv") if t["kept"] == "yes"]
    accs = sorted({t["uniprot_accession"] for t in targets if t["uniprot_accession"]})
    gene_of = {t["uniprot_accession"]: t["gene_symbol"] for t in targets}
    print(f"  mapping {len(accs)} accessions to Reactome pathways")

    rows = []
    for acc in accs:
        d, ret = fetch(URL.format(acc=acc), tag="reactome", pause=0.2)
        for p in (d or []):
            if not isinstance(p, dict):
                continue
            rows.append({
                "uniprot_accession": acc, "gene_symbol": gene_of.get(acc, ""),
                "pathway_id": p.get("stId", ""), "pathway_name": p.get("displayName", ""),
                "is_top_level": "", "species": (p.get("speciesName") or ""),
                "link_type": "observed",
                "db": "Reactome", "record_id": p.get("stId", ""),
                "source_url": f"https://reactome.org/content/detail/{p.get('stId','')}",
                "retrieved": ret,
            })

    write_csv(DATA / "db_reactome_pathways.csv", rows)
    print(f"  {len({r['pathway_id'] for r in rows})} distinct pathways")


if __name__ == "__main__":
    main()
