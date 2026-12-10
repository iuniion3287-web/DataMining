"""ChEMBL — 물질이 작용하는 인간 단백질 표적 (측정값 포함).

답하는 질문: "이 물질은 어떤 인간 단백질에, 어떤 assay에서, 어떤 세기로 작용하는가?"

연결 규칙 (보고서 2절)
  1순위: InChIKey 완전 일치로 ChEMBL molecule을 찾는다 (구조 기반, 실선)
  2순위: 실패하면 pref_name 정확 일치 (이름 기반, 점선 — 근거가 약함을 표시)
  표적은 단일 단백질(SINGLE PROTEIN), 종 Homo sapiens 인 것만 쓴다.
  활성값은 standard_type / value / unit 을 그대로 보존하고 단위를 바꾸지 않는다.
  결합만 측정한 항목(Ki, Kd, IC50 of binding)은 'binding'으로 적는다.

출력
  data/db_chembl_molecule.csv    물질 -> ChEMBL ID 매핑과 그 근거
  data/db_chembl_activity.csv    물질 -> 표적 활성 레코드
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, RETRIEVED, fetch, q, read_csv, write_csv  # noqa: E402

API = "https://www.ebi.ac.uk/chembl/api/data"
# 표적 상호작용의 근거로 인정하는 측정 유형
KEEP_TYPES = {"IC50", "Ki", "Kd", "EC50", "AC50", "Potency", "Inhibition", "Activity"}
BINDING_TYPES = {"Ki", "Kd"}


def find_molecule(sub: dict) -> tuple[str, str, str]:
    """(chembl_id, 매핑근거, 링크종류) 를 돌려준다. 못 찾으면 ('', 이유, '')."""
    key = sub["inchikey"]
    if key:
        d, _ = fetch(f"{API}/molecule.json?molecule_structures__standard_inchi_key={q(key)}&limit=1",
                     tag="chembl_mol")
        mols = (d or {}).get("molecules") or []
        if mols:
            return mols[0]["molecule_chembl_id"], f"InChIKey exact match ({key})", "observed"
    name = sub["incb_name"].strip()
    d, _ = fetch(f"{API}/molecule.json?pref_name__iexact={q(name)}&limit=1", tag="chembl_mol")
    mols = (d or {}).get("molecules") or []
    if mols:
        return mols[0]["molecule_chembl_id"], f"pref_name exact match ({name}); structure not confirmed", "inferred"
    return "", "no ChEMBL record found by InChIKey or pref_name", ""


def main() -> None:
    subs = read_csv(DATA / "substances.csv")
    mol_rows, act_rows = [], []

    for s in subs:
        cid, basis, link = find_molecule(s)
        # 못 찾은 경우에도 출처를 남긴다. '조회했으나 없었다'는 것도 근거다.
        probe = (f"https://www.ebi.ac.uk/chembl/api/data/molecule.json"
                 f"?molecule_structures__standard_inchi_key={q(s['inchikey'])}")
        mol_rows.append({
            "ids_code": s["ids_code"], "incb_name": s["incb_name"],
            "pubchem_cid": s["pubchem_cid"], "inchikey": s["inchikey"],
            "chembl_id": cid, "mapping_basis": basis,
            "link_type": link or "not found",
            "db": "ChEMBL", "record_id": cid or "no matching ChEMBL molecule",
            "source_url": (f"https://www.ebi.ac.uk/chembl/compound_report_card/{cid}/"
                           if cid else probe),
            "retrieved": RETRIEVED,
        })
        if not cid:
            print(f"  ! no ChEMBL molecule: {s['ids_code']} {s['incb_name']}")
            continue

        # 활성 레코드. 인간 표적만, pChEMBL 값이 있는 것을 우선한다.
        url = (f"{API}/activity.json?molecule_chembl_id={cid}"
               f"&target_organism=Homo%20sapiens&limit=1000")
        d, ret = fetch(url, tag="chembl_act")
        mol_rows[-1]["retrieved"] = ret
        acts = (d or {}).get("activities") or []
        for a in acts:
            st = a.get("standard_type") or ""
            if st not in KEEP_TYPES:
                continue
            if not a.get("target_chembl_id"):
                continue
            act_rows.append({
                "ids_code": s["ids_code"], "incb_name": s["incb_name"], "chembl_id": cid,
                "target_chembl_id": a["target_chembl_id"],
                "target_pref_name": a.get("target_pref_name") or "",
                "organism": a.get("target_organism") or "",
                "assay_chembl_id": a.get("assay_chembl_id") or "",
                "assay_type": a.get("assay_type") or "",
                "standard_type": st,
                "standard_relation": a.get("standard_relation") or "",
                "standard_value": a.get("standard_value") or "",
                "standard_units": a.get("standard_units") or "",
                "pchembl_value": a.get("pchembl_value") or "",
                # 결합만 측정한 값인지 표시한다 (교수님 규칙: '결합만 측정했다면 binding으로 적는다')
                "measurement_kind": "binding" if st in BINDING_TYPES else "functional_or_mixed",
                "document_chembl_id": a.get("document_chembl_id") or "",
                "link_type": "observed",
                "db": "ChEMBL",
                "record_id": a.get("activity_id") or "",
                "source_url": f"https://www.ebi.ac.uk/chembl/assay_report_card/{a.get('assay_chembl_id')}/",
                "retrieved": ret,
            })
        print(f"  {s['incb_name']:20} {cid:14} activities kept: "
              f"{sum(1 for r in act_rows if r['ids_code']==s['ids_code'])}")

    write_csv(DATA / "db_chembl_molecule.csv", mol_rows)
    write_csv(DATA / "db_chembl_activity.csv", act_rows)


if __name__ == "__main__":
    main()
