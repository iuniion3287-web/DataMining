"""STRING — 표적 단백질과 기능적으로 연결된 단백질 (네트워크 1단계 확장).

답하는 질문: "두 물질의 표적이 직접 겹치지 않아도, 표적끼리 서로 연결되어 있는가?"

ChEMBL 표적만 보면 서로 다른 수용체에 작용하는 두 물질은 공통 노드가 0이 된다.
STRING으로 표적의 이웃 단백질을 한 단계 넓히면, 같은 신호 모듈에서 만나는 경우를
잡을 수 있다. 다만 이웃 노드는 '분석자가 넓힌 연결'이므로 그림에서 점선으로 그리고
공통 노드 점수에서도 가중치를 낮춘다.

설정: 인간(9606), required_score=700 (high confidence), 표적당 최대 25개 이웃.

출력
  data/db_string_partners.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, q, read_csv, write_csv  # noqa: E402

REQUIRED_SCORE = 700
LIMIT = 25
URL = ("https://string-db.org/api/json/interaction_partners"
       "?identifiers={ident}&species=9606&limit={lim}&required_score={sc}"
       "&caller_identity=duksung_datamining_course")


def main() -> None:
    targets = [t for t in read_csv(DATA / "db_uniprot_targets.csv") if t["kept"] == "yes"]
    genes = sorted({t["gene_symbol"] for t in targets if t["gene_symbol"]})
    print(f"  expanding {len(genes)} target genes (score>={REQUIRED_SCORE}, <={LIMIT} partners each)")

    rows = []
    for g in genes:
        d, ret = fetch(URL.format(ident=q(g), lim=LIMIT, sc=REQUIRED_SCORE),
                       tag="string", pause=0.4)
        for x in (d or []):
            if not isinstance(x, dict):
                continue
            rows.append({
                "query_gene": g,
                "partner_gene": x.get("preferredName_B", ""),
                "string_id_a": x.get("stringId_A", ""), "string_id_b": x.get("stringId_B", ""),
                "combined_score": x.get("score", ""),
                "experimental_score": x.get("escore", ""),
                "database_score": x.get("dscore", ""),
                "textmining_score": x.get("tscore", ""),
                # STRING 이웃은 분석자가 넓힌 연결이다. 원 DB가 '물질-표적'으로 기록한 것이 아니다.
                "link_type": "inferred",
                "db": "STRING v12",
                "record_id": f"{x.get('stringId_A','')}-{x.get('stringId_B','')}",
                "source_url": f"https://string-db.org/network/{x.get('stringId_A','')}",
                "retrieved": ret,
            })
        if not d:
            print(f"    ! no STRING partners: {g}")

    write_csv(DATA / "db_string_partners.csv", rows)
    print(f"  {len(rows)} partner edges, {len({r['partner_gene'] for r in rows})} distinct partners")


if __name__ == "__main__":
    main()
