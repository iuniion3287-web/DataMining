"""INCB 대조표에서 분석 대상 물질을 선정해 data/substances.csv 를 만든다.

입력: data/source/INCB_PubChem_대조표.xlsx  (교수님 제공 수업 자료)
출력: data/substances.csv

선정 기준 (보고서 2절에서 설명한다)
  1) INCB Yellow List(1961 마약협약) 또는 Green List(1971 향정신협약)에 수록
  2) PubChem CID가 확정된 행만 사용. No match / 식물·혼합물 / CPS 통계 코드는 제외
  3) AO 613(발작)에 이르는 세 가지 약리군을 균형 있게 포함
       OPIOID      : MOR 작용 (AOP 233/234)
       STIMULANT   : 모노아민 수송체 작용 (AOP 223: SERT -> 발작)
       DEPRESSANT  : GABA-A 강화/억제 (AOP 10: GABA-A -> 발작)
  4) 교수님 자료가 '구조 대조 미확정'으로 표시한 행(Green PM 017, PT 002)은 제외

FAERS 조회명(faers_name)은 **분석자가 제안한 연결**이다. INCB의 INN 표기와 미국
FAERS의 generic name 표기가 다르기 때문이며, 그림에서 점선으로 표시한다.
근거 없이 짐작한 이름은 넣지 않고 빈칸으로 두어 검증 단계에서 제외한다.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, ROOT, RETRIEVED, write_csv  # noqa: E402

XLSX = DATA / "source" / "INCB_PubChem_대조표.xlsx"

# (IDS 코드, 약리군, FAERS generic name 후보, 매핑 근거)
# FAERS 이름이 ''이면 실세계 검증 단계에서 제외한다(결측을 숨기지 않는다).
SELECTION: list[tuple[str, str, str, str]] = [
    # ---------------- OPIOID : mu-opioid receptor agonists ----------------
    ("NF 001", "OPIOID", "fentanyl",          "INN=US generic"),
    ("NM 009", "OPIOID", "morphine",          "INN=US generic"),
    ("NM 002", "OPIOID", "methadone",         "INN=US generic"),
    ("NO 002", "OPIOID", "oxycodone",         "INN=US generic"),
    ("NC 005", "OPIOID", "codeine",           "INN=US generic"),
    ("NH 001", "OPIOID", "heroin",            "INCB HEROIN = diacetylmorphine; FAERS uses 'heroin'"),
    ("NH 002", "OPIOID", "hydrocodone",       "INN=US generic"),
    ("NH 004", "OPIOID", "hydromorphone",     "INN=US generic"),
    ("NP 001", "OPIOID", "meperidine",        "INN pethidine = US generic meperidine"),
    ("NO 003", "OPIOID", "oxymorphone",       "INN=US generic"),
    ("PB 006", "OPIOID", "buprenorphine",     "Green List Schedule III; INN=US generic"),
    ("PP 014", "OPIOID", "pentazocine",       "Green List Schedule III; INN=US generic"),
    ("ND 004", "OPIOID", "propoxyphene",      "INN dextropropoxyphene = US generic propoxyphene"),
    ("NS 001", "OPIOID", "sufentanil",        "INN=US generic"),

    # ------------- STIMULANT / HALLUCINOGEN : monoamine transporters -------------
    ("NC 004", "STIMULANT", "cocaine",            "INN=US generic"),
    ("PA 003", "STIMULANT", "amphetamine",        "INN amfetamine = US generic amphetamine"),
    ("PD 002", "STIMULANT", "dextroamphetamine",  "INN dexamfetamine = US generic dextroamphetamine"),
    ("PM 005", "STIMULANT", "methamphetamine",    "INN metamfetamine = US generic methamphetamine"),
    ("PM 007", "STIMULANT", "methylphenidate",    "INN=US generic"),
    ("PP 009", "STIMULANT", "phentermine",        "INN=US generic"),
    ("PM 011", "STIMULANT", "",                   "MDMA: no FAERS generic_name term; excluded from FAERS step"),
    ("PM 014", "STIMULANT", "",                   "tenamfetamine (MDA): no FAERS generic_name term"),
    ("PM 022", "STIMULANT", "",                   "mephedrone: no FAERS generic_name term"),
    ("PM 021", "STIMULANT", "",                   "MDPV: no FAERS generic_name term"),
    ("PC 010", "STIMULANT", "",                   "cathinone: no FAERS generic_name term"),
    ("PL 002", "STIMULANT", "",                   "LSD (lysergide): no FAERS generic_name term"),
    ("PP 013", "STIMULANT", "",                   "psilocybine: no FAERS generic_name term"),
    ("PP 005", "STIMULANT", "",                   "phencyclidine: no FAERS generic_name term"),

    # -------------- DEPRESSANT : GABA-A positive modulators --------------
    ("PD 006", "DEPRESSANT", "diazepam",         "INN=US generic"),
    ("PA 004", "DEPRESSANT", "alprazolam",       "INN=US generic"),
    ("PC 005", "DEPRESSANT", "clonazepam",       "INN=US generic"),
    ("PL 004", "DEPRESSANT", "lorazepam",        "INN=US generic"),
    ("PM 016", "DEPRESSANT", "midazolam",        "INN=US generic"),
    ("PT 005", "DEPRESSANT", "triazolam",        "INN=US generic"),
    ("PO 001", "DEPRESSANT", "oxazepam",         "INN=US generic"),
    ("PT 003", "DEPRESSANT", "temazepam",        "INN=US generic"),
    ("PC 003", "DEPRESSANT", "chlordiazepoxide", "INN=US generic"),
    ("PC 004", "DEPRESSANT", "clobazam",         "INN=US generic"),
    ("PZ 002", "DEPRESSANT", "zolpidem",         "INN=US generic"),
    ("PP 008", "DEPRESSANT", "phenobarbital",    "INN=US generic"),
    ("PP 002", "DEPRESSANT", "pentobarbital",    "INN=US generic"),
    ("PG 002", "DEPRESSANT", "sodium oxybate",   "INN GHB = approved drug sodium oxybate in FAERS"),
    ("PF 002", "DEPRESSANT", "",                 "flunitrazepam: not US-marketed, no FAERS generic_name term"),
    ("PN 002", "DEPRESSANT", "",                 "nitrazepam: not US-marketed"),
    ("PC 018", "DEPRESSANT", "carisoprodol",     "INN=US generic"),
    ("PM 003", "DEPRESSANT", "meprobamate",      "INN=US generic"),
]


def main() -> None:
    import openpyxl

    wb = openpyxl.load_workbook(XLSX, data_only=True)
    index: dict[str, dict] = {}
    for sheet, listname in (("Yellow List (마약)", "INCB Yellow List (65th ed., 2026-07)"),
                            ("Green List (향정신)", "INCB Green List (36th ed., 2025)")):
        ws = wb[sheet]
        rows = list(ws.iter_rows(values_only=True))
        hdr = [str(c).strip() if c is not None else "" for c in rows[0]]
        col = {name: i for i, name in enumerate(hdr)}
        for r in rows[1:]:
            ids = (r[col["IDS 코드"]] or "").strip()
            if not ids or ids in index:   # 같은 IDS가 여러 Schedule에 중복될 수 있어 첫 행만 사용
                continue
            index[ids] = {
                "ids_code": ids,
                "incb_list": listname,
                "schedule": r[col["스케줄"]],
                "incb_name": r[col["약물명(일반명/INN)"]],
                "other_name": r[col["기타명(다른 일반명)"]] or "",
                "cas": r[col["CAS Number (INCB 기재)"]] or "",
                "pubchem_cid": r[col["CID"]],
                "inchikey": r[col["InChIKey"]] or "",
                "smiles": r[col["SMILES (Isomeric)"]] or "",
                "formula": r[col["분자식"]] or "",
                "mw": r[col["분자량"]] or "",
                "incb_pdf_page": r[col["원본 PDF 페이지"]],
                "match_grade": r[col["조회 방법 (참고 등급)"]] or "",
                "review_note": r[col["검토 사항"]] or "",
            }

    out, missing = [], []
    for ids, group, faers, note in SELECTION:
        rec = index.get(ids)
        if rec is None or not rec["pubchem_cid"]:
            missing.append(ids)
            continue
        if rec["review_note"]:          # 구조 대조 미확정 행은 쓰지 않는다
            missing.append(ids + " (review_note)")
            continue
        out.append({
            **rec,
            "group": group,
            "faers_name": faers,
            "faers_map_basis": note,
            "source_db": "INCB + PubChem (course dataset)",
            "source_url": f"https://pubchem.ncbi.nlm.nih.gov/compound/{rec['pubchem_cid']}",
            "retrieved": RETRIEVED,
        })

    fields = ["ids_code", "incb_list", "schedule", "incb_name", "other_name", "group",
              "cas", "pubchem_cid", "inchikey", "smiles", "formula", "mw",
              "incb_pdf_page", "match_grade", "faers_name", "faers_map_basis",
              "source_db", "source_url", "retrieved"]
    write_csv(DATA / "substances.csv", out, fields)

    n_faers = sum(1 for r in out if r["faers_name"])
    print(f"  selected {len(out)} substances "
          f"({sum(r['group']=='OPIOID' for r in out)} opioid / "
          f"{sum(r['group']=='STIMULANT' for r in out)} stimulant / "
          f"{sum(r['group']=='DEPRESSANT' for r in out)} depressant)")
    print(f"  FAERS-mappable: {n_faers}/{len(out)}")
    if missing:
        print("  skipped:", ", ".join(missing))


if __name__ == "__main__":
    main()
