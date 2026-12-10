"""서로 다른 DB에서 모은 자료를 하나의 '물질 - 노드' 표로 합친다.

이 파일이 보고서 필수 2번(서로 다른 데이터를 연결한 방법)의 실제 구현이다.

노드란 무엇인가
  물질이 연결되는 생물학적 대상. 다섯 종류를 쓴다.
    TARGET        ChEMBL이 측정한 인간 단백질 표적 (UniProt accession -> gene symbol)
    CTD_GENE      CTD가 문헌에서 큐레이션한 인간 유전자
    PATHWAY       표적이 속한 Reactome 경로
    STRING_NB     표적과 high-confidence로 연결된 STRING 이웃 단백질
    AOP_EVENT     AOP-Wiki의 MIE/KE/AO 사건
    PHARMGENE     CPIC/ClinPGx의 약물반응 유전자

연결 규칙 (이름이 비슷하다는 이유로 합치지 않는다)
  물질  -> ChEMBL molecule : InChIKey 완전 일치 우선, 실패 시 이름 일치(점선)
  표적  -> 유전자          : ChEMBL target -> UniProt accession -> gene symbol
  유전자 -> 경로            : UniProt accession -> Reactome
  유전자 -> AOP 사건        : data/map_aop_mie_genes.csv (분석자가 만든 연결, 점선)
  물질  -> CTD/CPIC        : CAS 또는 INN 이름 (DB가 돌려준 레코드 ID를 함께 기록)

link_type
  observed  해당 DB가 직접 기록한 관계      -> 그림에서 실선
  inferred  분석자가 제안하거나 확장한 관계  -> 그림에서 점선, 점수 가중치 절반

출력
  experiment/tables/nodes_long.csv     물질 x 노드 (근거 열 포함)
  experiment/tables/node_summary.csv   노드 종류별 개수
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "experiment" / "tables"
OUT.mkdir(parents=True, exist_ok=True)

# 활성이 이 값보다 약한 표적은 '표적'으로 보지 않는다.
# pChEMBL 5.0 = 10 uM. 약리학에서 흔히 쓰는 하한이며, 보고서에 기준을 적는다.
PCHEMBL_MIN = 5.0
# 분석자가 넓힌 연결에 주는 가중치
INFERRED_WEIGHT = 0.5


def rd(name: str) -> list[dict]:
    p = DATA / name
    if not p.exists():
        print(f"  (건너뜀: {name} 없음)")
        return []
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main() -> None:
    subs = rd("substances.csv")
    sub_of_ids = {s["ids_code"]: s for s in subs}
    rows: list[dict] = []

    def add(ids, ntype, nid, label, db, link, evidence, src):
        rows.append({
            "ids_code": ids, "incb_name": sub_of_ids[ids]["incb_name"],
            "group": sub_of_ids[ids]["group"],
            "node_type": ntype, "node_id": nid, "node_label": label,
            "source_db": db, "link_type": link,
            "weight": 1.0 if link == "observed" else INFERRED_WEIGHT,
            "evidence": evidence, "source_url": src,
        })

    # ---------- 1. TARGET : ChEMBL 활성 -> UniProt 유전자 ----------
    gene_of_target, acc_of_target = {}, {}
    for t in rd("db_uniprot_targets.csv"):
        if t["kept"] == "yes":
            gene_of_target[t["target_chembl_id"]] = t["gene_symbol"]
            acc_of_target[t["target_chembl_id"]] = t["uniprot_accession"]

    best: dict[tuple[str, str], dict] = {}
    for a in rd("db_chembl_activity.csv"):
        g = gene_of_target.get(a["target_chembl_id"])
        if not g:
            continue
        try:
            p = float(a["pchembl_value"]) if a["pchembl_value"] else None
        except ValueError:
            p = None
        if p is None or p < PCHEMBL_MIN:
            continue
        k = (a["ids_code"], g)
        if k not in best or p > best[k]["p"]:
            best[k] = {"p": p, "a": a}
    for (ids, g), v in best.items():
        a = v["a"]
        add(ids, "TARGET", g, g, "ChEMBL+UniProt", "observed",
            f"{a['standard_type']} {a['standard_value']} {a['standard_units']} "
            f"(pChEMBL {v['p']:.2f}, {a['measurement_kind']}, assay {a['assay_chembl_id']})",
            f"https://www.ebi.ac.uk/chembl/assay_report_card/{a['assay_chembl_id']}/")

    # ---------- 2. CTD_GENE : 문헌 큐레이션 유전자 ----------
    for c in rd("db_ctd_genes.csv"):
        if not c["gene_symbol"]:
            continue
        add(c["ids_code"], "CTD_GENE", c["gene_symbol"], c["gene_symbol"], "CTD", "observed",
            f"curated chemical-gene interaction; PMIDs {c['pubmed_ids'][:60]}",
            c["source_url"])

    # ---------- 3. PATHWAY : 표적 -> Reactome ----------
    paths_of_gene: dict[str, list[dict]] = defaultdict(list)
    for p in rd("db_reactome_pathways.csv"):
        if p["gene_symbol"]:
            paths_of_gene[p["gene_symbol"]].append(p)
    for (ids, g) in best:
        for p in paths_of_gene.get(g, []):
            add(ids, "PATHWAY", p["pathway_id"], p["pathway_name"], "Reactome", "observed",
                f"target {g} is a participant of this pathway", p["source_url"])

    # ---------- 4. STRING_NB : 표적의 고신뢰 이웃 ----------
    nb_of_gene: dict[str, list[dict]] = defaultdict(list)
    for s in rd("db_string_partners.csv"):
        nb_of_gene[s["query_gene"]].append(s)
    for (ids, g) in best:
        for s in nb_of_gene.get(g, []):
            if not s["partner_gene"]:
                continue
            add(ids, "STRING_NB", s["partner_gene"], s["partner_gene"], "STRING v12", "inferred",
                f"high-confidence partner of target {g} (combined score {s['combined_score']})",
                s["source_url"])

    # ---------- 5. AOP_EVENT : 유전자 -> AOP 사건 (분석자 연결) ----------
    aop_map = rd("map_aop_mie_genes.csv")
    ev_of_gene: dict[str, list[dict]] = defaultdict(list)
    for m in aop_map:
        ev_of_gene[m["gene_symbol"]].append(m)
    for (ids, g) in best:
        for m in ev_of_gene.get(g, []):
            add(ids, "AOP_EVENT", f"E{m['event_id']}", m["event_title"],
                "AOP-Wiki", "inferred",
                f"target {g} assigned to {m['role']} {m['event_id']} of AOP {m['aop_id']}; "
                f"{m['justification'][:90]}", m["source_url"])

    # ---------- 6. PHARMGENE : CPIC 약물반응 유전자 ----------
    for c in rd("db_clinpgx_pairs.csv"):
        add(c["ids_code"], "PHARMGENE", c["gene_symbol"], c["gene_symbol"],
            "ClinPGx / CPIC", "observed",
            f"CPIC level {c['cpic_level']} (ClinPGx {c['clinpgx_level']}); "
            f"guideline={c['has_guideline']}", c["source_url"])

    # 같은 (물질, 노드종류, 노드) 중복 제거 — 근거가 여럿이면 observed 를 남긴다.
    uniq: dict[tuple, dict] = {}
    for r in rows:
        k = (r["ids_code"], r["node_type"], r["node_id"])
        if k not in uniq or (uniq[k]["link_type"] == "inferred" and r["link_type"] == "observed"):
            uniq[k] = r
    final = sorted(uniq.values(), key=lambda r: (r["ids_code"], r["node_type"], r["node_id"]))

    with open(OUT / "nodes_long.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(final[0].keys()))
        w.writeheader()
        w.writerows(final)
    print(f"  wrote experiment/tables/nodes_long.csv ({len(final)} rows)")

    # 요약
    summ: dict[str, dict] = {}
    for r in final:
        s = summ.setdefault(r["node_type"], {"node_type": r["node_type"], "source_db": r["source_db"],
                                             "link_type": r["link_type"], "rows": 0,
                                             "distinct_nodes": set(), "substances": set()})
        s["rows"] += 1
        s["distinct_nodes"].add(r["node_id"])
        s["substances"].add(r["ids_code"])
    out = []
    for s in summ.values():
        out.append({"node_type": s["node_type"], "source_db": s["source_db"],
                    "link_type": s["link_type"], "rows": s["rows"],
                    "distinct_nodes": len(s["distinct_nodes"]),
                    "substances_covered": len(s["substances"])})
    out.sort(key=lambda r: -r["rows"])
    with open(OUT / "node_summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    for r in out:
        print(f"    {r['node_type']:11} {r['source_db']:16} rows={r['rows']:6} "
              f"nodes={r['distinct_nodes']:6} substances={r['substances_covered']:3}")


if __name__ == "__main__":
    main()
