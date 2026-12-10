"""AOP-Wiki — 발작(seizure)에 이르는 독성발현경로의 사건 사슬.

답하는 질문: "발작이라는 부작용 앞에는 어떤 분자·세포 사건이 있는가?
             그 사건들은 어떤 유전자·단백질에 대응하는가?"

사용하는 AOP
  AOP 10  GABA-A 이온통로 picrotoxin 부위 결합 -> 성체 뇌 간질성 발작   (수업에서 다룬 경로)
  AOP 223 세로토닌 수송체(SERT) 활성 증가 -> 발작
  AOP 233 mu-오피오이드 수용체 작용 -> K+ 통로 개방 -> 진통
  AOP 234 mu-오피오이드 수용체 작용 -> Ca2+ 통로 억제 -> 진통

AOP 233/234는 종점이 진통(analgesia)이며 발작 AOP가 아니다. 오피오이드가 어떤
사건 사슬로 신경 흥분성에 관여하는지를 같은 어휘(KE)로 적기 위해 포함한다.
이 차이는 보고서의 한계에 적는다.

출력
  data/db_aopwiki_aops.csv     AOP의 작성·OECD 상태 (인용 가능 여부 확인용)
  data/db_aopwiki_events.csv   AOP별 사건(MIE/KE/AO)과 사건 ID
  data/db_aopwiki_kers.csv     사건 사이의 방향성 관계와 근거 수준
  data/db_aopwiki_stressors.csv AOP에 대표 스트레서로 기록된 물질
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import DATA, fetch, write_csv  # noqa: E402

AOPS = {
    10:  "Binding to the picrotoxin site of ionotropic GABA receptors leading to epileptic seizures in adult brain",
    223: "Serotonin transporter activation to seizure",
    233: "Mu Opioid Receptor Agonism leading to Analgesia via K Channel Opening",
    234: "Mu Opioid Receptor Agonism leading to Analgesia via Ca Channel Inhibition",
}


def strip(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).replace("&amp;", "&").strip()


def heading_pos(html: str, text: str) -> int:
    """실제 제목 태그(목차 링크가 아닌)의 위치."""
    best = -1
    for m in re.finditer(rf"<h[1-6][^>]*>\s*{re.escape(text)}", html, re.I):
        best = m.end()
    return best


def block_after(html: str, text: str) -> str:
    i = heading_pos(html, text)
    if i < 0:
        return ""
    rest = html[i:]
    nxt = re.search(r"<h[1-6][^>]*>", rest)
    return rest[: nxt.start()] if nxt else rest


def table_rows(block: str) -> list[list[str]]:
    out = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", block, re.S):
        cells = [strip(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if cells:
            out.append(cells)
    return out


def main() -> None:
    ev_rows, ker_rows, aop_rows, st_rows = [], [], [], []

    for aid, title in AOPS.items():
        url = f"https://aopwiki.org/aops/{aid}"
        html, ret = fetch(url, parse="text", tag="aopwiki")
        html = html or ""

        # --- OECD / 작성 상태: 'Do not cite' 자료를 근거로 쓰지 않기 위해 반드시 읽는다 ---
        m = re.search(r'<section id="oecd-information-table">(.*?)</section>', html, re.S)
        rows = table_rows(m.group(1)) if m else []
        status = {}
        if len(rows) >= 2:
            status = {h.strip().lower(): v for h, v in zip(rows[0], rows[1])}
        # 작성 단계는 본문 어딘가에 문장으로 적혀 있다.
        page_txt = strip(html).lower()
        do_not_cite = "do not cite" in page_txt
        under_dev = "under development" in page_txt
        oecd_status = status.get("oecd status", "")
        aop_rows.append({
            "aop_id": aid, "title": title,
            "oecd_project": status.get("oecd project #", ""),
            "oecd_status": oecd_status,
            "reviewers_report": status.get("reviewer's reports", ""),
            "oecd_ilibrary": status.get("oecd ilibrary published version", ""),
            # 근거 등급: OECD 승인 > 개발 중. 결론의 확신 수준을 이 열로 조절한다.
            "evidence_tier": "OECD-endorsed" if "endorsed" in oecd_status.lower()
                             else ("under development" if under_dev or not oecd_status else "listed"),
            "do_not_cite_flag": "yes" if do_not_cite else "no",
            "citable": "no" if do_not_cite else "yes",
            "db": "AOP-Wiki", "record_id": f"AOP {aid}",
            "source_url": url, "license": "CC BY-SA", "retrieved": ret,
        })

        # --- 사건: Type / Event ID / Title 표 ---
        ev_block = block_after(html, "Adverse Outcomes (AO)")
        n_ev = 0
        for row in table_rows(ev_block):
            if len(row) < 3 or row[0] not in ("MIE", "KE", "AO"):
                continue
            ev_rows.append({
                "aop_id": aid, "event_id": row[1], "role": row[0], "event_title": row[2],
                "db": "AOP-Wiki", "record_id": f"Event {row[1]}",
                "source_url": f"https://aopwiki.org/events/{row[1]}",
                "link_type": "observed", "retrieved": ret,
            })
            n_ev += 1

        # --- KER: Title / Adjacency / Evidence / Quantitative Understanding ---
        ker_block = block_after(html, "Relationships Between Two Key Events")
        ids = dict(re.findall(r'href="/relationships/(\d+)"', ker_block) and
                   [(i, i) for i in re.findall(r'href="/relationships/(\d+)"', ker_block)])
        rel_ids = re.findall(r'href="/relationships/(\d+)"', ker_block)
        n_ker = 0
        for row in table_rows(ker_block):
            if len(row) < 3 or row[1] not in ("adjacent", "non-adjacent"):
                continue
            rid = rel_ids[n_ker] if n_ker < len(rel_ids) else ""
            up, _, down = row[0].partition(" leads to ")
            ker_rows.append({
                "aop_id": aid, "ker_id": rid,
                "upstream_event_title": up, "downstream_event_title": down,
                "adjacency": row[1], "evidence": row[2],
                "quantitative_understanding": row[3] if len(row) > 3 else "",
                "db": "AOP-Wiki", "record_id": f"KER {rid}",
                "source_url": f"https://aopwiki.org/relationships/{rid}",
                "link_type": "observed", "retrieved": ret,
            })
            n_ker += 1

        # --- 대표 스트레서 ---
        st_block = block_after(html, "Prototypical Stressors")
        n_st = 0
        for row in table_rows(st_block):
            name = row[-1] if row else ""
            if not name or name.lower() in ("name", "stressor"):
                continue
            st_rows.append({
                "aop_id": aid, "stressor_name": name,
                "db": "AOP-Wiki", "record_id": f"AOP {aid} stressor",
                "source_url": url, "link_type": "observed", "retrieved": ret,
            })
            n_st += 1

        print(f"  AOP {aid}: events={n_ev} kers={n_ker} stressors={n_st} "
              f"tier={aop_rows[-1]['evidence_tier']} citable={aop_rows[-1]['citable']}")

    write_csv(DATA / "db_aopwiki_aops.csv", aop_rows)
    write_csv(DATA / "db_aopwiki_events.csv", ev_rows)
    write_csv(DATA / "db_aopwiki_kers.csv", ker_rows)
    write_csv(DATA / "db_aopwiki_stressors.csv", st_rows)

    # 두 발작 AOP가 식별자 수준에서 사건을 공유하는지 직접 확인한다.
    by = {}
    for r in ev_rows:
        by.setdefault(int(r["aop_id"]), set()).add(r["event_id"])
    for a, b in ((10, 223), (233, 234), (10, 233)):
        print(f"  shared events AOP {a} & {b}: {sorted(by.get(a,set()) & by.get(b,set())) or 'none'}")


if __name__ == "__main__":
    main()
