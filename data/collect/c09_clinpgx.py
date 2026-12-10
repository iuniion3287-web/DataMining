"""ClinPGx / CPIC API — 약물 반응에 영향을 주는 유전 변이 (개인별 부작용 차이).

답하는 질문: "같은 용량을 써도 사람마다 반응이 달라지게 만드는 유전자는 무엇인가?
             그 유전자는 이 물질의 대사 효소인가, 표적인가?"

추가 점수 항목(개인별 부작용 차이)의 근거가 된다. CPIC은 유전자-약물 쌍마다
근거 등급(cpiclevel A/B/C/D, ClinPGx level 1A~4)을 부여하므로, 근거가 강한 쌍만
결론에 쓰고 나머지는 표에만 남긴다.

주의: 이 자료는 약물 한 개의 반응 변이를 말한다. 두 물질 조합의 유전적 차이를
직접 측정한 자료가 아니다. 이 한계를 보고서에 적는다.

출력
  data/db_clinpgx_pairs.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, read_csv, write_csv  # noqa: E402

API = "https://api.cpicpgx.org/v1"

# INCB INN -> CPIC drug name. CPIC은 미국 임상 명칭을 쓴다. 분석자가 지정한 매핑이다.
CPIC_NAME = {
    "PETHIDINE": "meperidine",
    "AMFETAMINE": "amphetamine",
    "DEXAMFETAMINE": "dextroamphetamine",
    "METAMFETAMINE": "methamphetamine",
    "DEXTROPROPOXYPHENE": "propoxyphene",
    "GAMMA-HYDROXYBUTIRIC ACID": "sodium oxybate",
    "HEROIN": "diacetylmorphine",
}


def main() -> None:
    subs = read_csv(DATA / "substances.csv")

    drugs, _ = fetch(f"{API}/drug?select=drugid,name,clinpgxid,rxnormid&limit=5000", tag="cpic_drug")
    by_name = {d["name"].lower(): d for d in (drugs or [])}

    pairs, ret = fetch(
        f"{API}/pair?select=pairid,genesymbol,drugid,cpiclevel,clinpgxlevel,guidelineid,citations"
        f"&limit=5000", tag="cpic_pair")
    by_drugid: dict[str, list] = {}
    for p in (pairs or []):
        by_drugid.setdefault(p["drugid"], []).append(p)

    rows: list[dict] = []
    coverage: list[dict] = []
    for s in subs:
        inn = s["incb_name"].strip().upper()
        cand = CPIC_NAME.get(inn, s["incb_name"].strip().lower())
        basis = "CPIC drug name mapped by analyst" if inn in CPIC_NAME else "INN matches CPIC drug name"
        d = by_name.get(cand.lower())
        if not d:
            coverage.append({"ids_code": s["ids_code"], "incb_name": s["incb_name"],
                             "cpic_query_name": cand, "status": "drug not listed in CPIC",
                             "n_gene_pairs": 0, "retrieved": ret})
            print(f"  {s['incb_name']:20} -> drug not listed in CPIC ({cand})")
            continue
        got = by_drugid.get(d["drugid"], [])
        coverage.append({"ids_code": s["ids_code"], "incb_name": s["incb_name"],
                         "cpic_query_name": d["name"],
                         "status": "listed with gene pairs" if got else "listed, no gene pair",
                         "n_gene_pairs": len(got), "retrieved": ret})
        if not got:
            print(f"  {s['incb_name']:20} -> {d['name']:18} listed in CPIC but no gene pair")
            continue
        for p in got:
            rows.append({
                "ids_code": s["ids_code"], "incb_name": s["incb_name"],
                "cpic_drug_name": d["name"], "mapping_basis": basis,
                "clinpgx_drug_id": d.get("clinpgxid", ""), "rxnorm_id": d.get("rxnormid", ""),
                "gene_symbol": p["genesymbol"],
                "cpic_level": p.get("cpiclevel", ""), "clinpgx_level": p.get("clinpgxlevel", ""),
                "has_guideline": "yes" if p.get("guidelineid") else "no",
                "pmids": ";".join(str(c) for c in (p.get("citations") or [])),
                # 근거가 강한 쌍만 결론에 쓴다.
                "strong_evidence": "yes" if str(p.get("cpiclevel", "")).startswith(("A", "B")) else "no",
                "link_type": "observed",
                "db": "ClinPGx / CPIC",
                "record_id": f"pair {p['pairid']}",
                "source_url": f"https://www.pharmgkb.org/chemical/{d.get('clinpgxid','')}",
                "retrieved": ret,
            })
        print(f"  {s['incb_name']:20} -> {d['name']:18} genes: "
              + ", ".join(f"{p['genesymbol']}({p.get('cpiclevel')})" for p in got))

    write_csv(DATA / "db_clinpgx_pairs.csv", rows)
    write_csv(DATA / "db_clinpgx_coverage.csv", coverage)
    from collections import Counter
    print("  coverage:", dict(Counter(c["status"] for c in coverage)))
    print(f"  {len({r['gene_symbol'] for r in rows})} distinct pharmacogenes; "
          f"{sum(1 for r in rows if r['strong_evidence']=='yes')} strong-evidence pairs")


if __name__ == "__main__":
    main()
