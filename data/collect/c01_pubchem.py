"""PubChem (PUG REST) — 식별 계층.

답하는 질문: "이 INCB 항목이 가리키는 화합물의 표준 구조 식별자는 무엇이고,
             수업 자료의 CID/InChIKey가 PubChem 현재 레코드와 일치하는가?"

출력
  data/db_pubchem_identity.csv   CID별 표준 식별자 + 수업자료와의 일치 여부
  data/db_pubchem_synonyms.csv   동의어(다른 DB 이름 조회의 근거가 된다)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, read_csv, write_csv  # noqa: E402

BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid"
PROPS = "MolecularFormula,MolecularWeight,CanonicalSMILES,InChIKey,IUPACName"


def main() -> None:
    subs = read_csv(DATA / "substances.csv")
    cids = [s["pubchem_cid"] for s in subs]

    ident, syn_rows = [], []

    # 속성은 100개씩 묶어 조회한다 (PUG REST 권장).
    for i in range(0, len(cids), 100):
        chunk = cids[i:i + 100]
        url = f"{BASE}/{','.join(chunk)}/property/{PROPS}/JSON"
        payload, ret = fetch(url, tag="pubchem_prop")
        got = {str(p["CID"]): p for p in (payload or {}).get("PropertyTable", {}).get("Properties", [])}
        for s in subs:
            if s["pubchem_cid"] not in chunk:
                continue
            p = got.get(s["pubchem_cid"], {})
            live_key = p.get("InChIKey", "")
            ident.append({
                "ids_code": s["ids_code"],
                "incb_name": s["incb_name"],
                "pubchem_cid": s["pubchem_cid"],
                "inchikey_course_file": s["inchikey"],
                "inchikey_pubchem_live": live_key,
                # 수업 자료의 InChIKey가 PubChem 현재 레코드와 같은지 직접 확인한다.
                "inchikey_match": "match" if live_key and live_key == s["inchikey"]
                                  else ("mismatch" if live_key else "not_returned"),
                "formula": p.get("MolecularFormula", ""),
                "mw": p.get("MolecularWeight", ""),
                "iupac_name": p.get("IUPACName", ""),
                "db": "PubChem",
                "record_id": f"CID {s['pubchem_cid']}",
                "source_url": f"https://pubchem.ncbi.nlm.nih.gov/compound/{s['pubchem_cid']}",
                "retrieved": ret,
            })

    # 동의어: 다른 DB를 이름으로 조회할 때의 근거가 된다.
    for s in subs:
        payload, ret = fetch(f"{BASE}/{s['pubchem_cid']}/synonyms/JSON", tag="pubchem_syn")
        names = []
        try:
            names = payload["InformationList"]["Information"][0]["Synonym"]
        except Exception:  # noqa: BLE001
            pass
        for n in names[:40]:          # 상위 40개만. 전체는 raw_cache에 남아 있다.
            syn_rows.append({
                "ids_code": s["ids_code"],
                "pubchem_cid": s["pubchem_cid"],
                "synonym": n,
                "db": "PubChem",
                "record_id": f"CID {s['pubchem_cid']}",
                "source_url": f"https://pubchem.ncbi.nlm.nih.gov/compound/{s['pubchem_cid']}#section=Synonyms",
                "retrieved": ret,
            })

    write_csv(DATA / "db_pubchem_identity.csv", ident)
    write_csv(DATA / "db_pubchem_synonyms.csv", syn_rows)
    bad = [r for r in ident if r["inchikey_match"] != "match"]
    print(f"  InChIKey match: {len(ident)-len(bad)}/{len(ident)}")
    for r in bad:
        print(f"    ! {r['ids_code']} {r['incb_name']}: {r['inchikey_match']}")


if __name__ == "__main__":
    main()
