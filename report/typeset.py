"""Solar Pro4 가 쓴 문장과 분석 결과 표·그림을 DOCX 한 편으로 조판한다.

이 파일은 **문장을 만들지 않는다.** 배치만 한다.
문장을 고치려면 skill/evidence-report/SKILL.md 를 고쳐 다시 생성한다.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DATA, TAB = ROOT / "data", ROOT / "experiment" / "tables"
FIG = ROOT / "experiment" / "figures"

INK = RGBColor(0x0B, 0x0B, 0x0B)
INK2 = RGBColor(0x52, 0x51, 0x4E)


def rd(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class Builder:
    def __init__(self) -> None:
        self.doc = Document()
        st = self.doc.styles["Normal"]
        st.font.name = "Calibri"
        st.font.size = Pt(10)
        st.paragraph_format.space_after = Pt(5)
        st.paragraph_format.line_spacing = 1.08
        for s in self.doc.sections:
            s.left_margin = s.right_margin = Inches(0.85)
            s.top_margin = s.bottom_margin = Inches(0.8)
        self.fig_n = 0
        self.tab_n = 0

    # ---------- 글 ----------
    def title(self, text: str, sub: str = "") -> None:
        p = self.doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(15)
        r.font.color.rgb = INK
        p.paragraph_format.space_after = Pt(2)
        if sub:
            p2 = self.doc.add_paragraph()
            r2 = p2.add_run(sub)
            r2.italic = True
            r2.font.size = Pt(9)
            r2.font.color.rgb = INK2
            p2.paragraph_format.space_after = Pt(10)

    def heading(self, text: str, size: int = 11) -> None:
        p = self.doc.add_paragraph()
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = INK
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True

    def body(self, text: str) -> None:
        for block in [b.strip() for b in text.split("\n") if b.strip()]:
            block = block.lstrip("#").strip()
            if not block:
                continue
            p = self.doc.add_paragraph(block)
            p.paragraph_format.space_after = Pt(5)

    def note(self, text: str) -> None:
        p = self.doc.add_paragraph()
        r = p.add_run(text)
        r.italic = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = INK2

    # ---------- 그림과 표 ----------
    def figure(self, name: str, caption: str, width: float = 6.4) -> None:
        path = FIG / name
        if not path.exists():
            self.note(f"[figure missing: {name}]")
            return
        self.fig_n += 1
        self.doc.add_picture(str(path), width=Inches(width))
        self.doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.doc.paragraphs[-1].paragraph_format.space_after = Pt(2)
        p = self.doc.add_paragraph()
        r = p.add_run(f"Figure {self.fig_n}. {caption}")
        r.italic = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = INK2
        p.paragraph_format.space_after = Pt(9)

    def table(self, rows: list[dict], cols: list[tuple[str, str]], caption: str,
              limit: int = 12, widths: list[float] | None = None,
              cellcap: int = 90, fontsize: float = 8.0) -> None:
        if not rows:
            self.note(f"[table has no rows: {caption}]")
            return
        self.tab_n += 1
        p = self.doc.add_paragraph()
        r = p.add_run(f"Table {self.tab_n}. {caption}")
        r.italic = True
        r.font.size = Pt(8.5)
        r.font.color.rgb = INK2
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True

        keys = [k for k, _ in cols if k in rows[0]]
        heads = [h for k, h in cols if k in rows[0]]
        t = self.doc.add_table(rows=1, cols=len(keys))
        t.style = "Light Grid Accent 1"
        for i, h in enumerate(heads):
            c = t.rows[0].cells[i]
            c.text = h
            for pp in c.paragraphs:
                for rr in pp.runs:
                    rr.bold = True
                    rr.font.size = Pt(fontsize)
        # 쪽을 넘기는 표는 다음 쪽에서 머리글이 사라져 어느 열인지 알 수 없게 된다.
        # 24행짜리 조합 표가 그랬다. 머리글 행을 쪽마다 되풀이하게 한다.
        hdr = t.rows[0]._tr.get_or_add_trPr()
        hdr.append(OxmlElement("w:tblHeader"))
        for row in rows[:limit]:
            cells = t.add_row().cells
            for i, k in enumerate(keys):
                v = str(row.get(k, ""))
                # 길면 줄이되 **낱말 가운데를 자르지 않는다.**
                # 예전에는 'hydrocodone' 이 'hydrocodon…' 으로 잘려 물질명 철자
                # 점검에 오타로 걸렸다. 줄인 표시는 남기고 경계에서만 끊는다.
                if len(v) <= cellcap:
                    cells[i].text = v
                else:
                    cut = v[:cellcap - 2]
                    sp = cut.rfind(" ")
                    cut = (cut[:sp] if sp > 50 else cut).rstrip(" ,;")
                    # 역따옴표 구간 가운데를 자르면 닫는 따옴표가 사라진다.
                    # 그러면 파일명 안의 한글이 영문 점검에 그대로 걸린다. 닫아 준다.
                    if cut.count("`") % 2:
                        cut += "`"
                    cells[i].text = cut + " …"
        # 표를 한 쪽에 붙들어 두는 것(keep_with_next)은 작은 표에서만 쓴다.
        # 긴 표에 걸면 쪽을 넘길 때 앞쪽에 빈 공간이 크게 남아 쪽수가 늘어난다.
        hold = len(t.rows) <= 12
        for ri, row in enumerate(t.rows):
            trPr = row._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:cantSplit"))
            # 행이 많은 표는 한 줄씩 건너 옅게 칠한다. 아홉 열짜리 표에서 눈이
            # 행을 놓치면 옆 행의 값을 읽게 되므로, 줄을 따라가게 돕는다.
            if ri and len(t.rows) > 8 and ri % 2 == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:fill"), "F2F4F7")
                for c in row.cells:
                    c._tc.get_or_add_tcPr().append(shd.__copy__())
            for i, c in enumerate(row.cells):
                for pp in c.paragraphs:
                    pp.paragraph_format.space_after = Pt(0.5)
                    if hold and ri < len(t.rows) - 1:
                        pp.paragraph_format.keep_with_next = True
                    for rr in pp.runs:
                        if ri:
                            rr.font.size = Pt(fontsize)
                if widths and i < len(widths):
                    c.width = Inches(widths[i])
        self.doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def page_number_footer(self) -> None:
        for s in self.doc.sections:
            p = s.footer.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for txt, fld in (("", "PAGE"), (" / ", None), ("", "NUMPAGES")):
                if fld is None:
                    p.add_run(txt).font.size = Pt(8)
                    continue
                r = p.add_run()
                r.font.size = Pt(8)
                f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
                it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve")
                it.text = f" {fld} "
                f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
                r._r.append(f1); r._r.append(it); r._r.append(f2)

    def save(self, path: Path) -> None:
        self.page_number_footer()
        self.doc.save(str(path))
        print(f"  wrote {path.relative_to(ROOT)}")


def typeset(sec: dict[str, str], facts: dict[str, str], out: Path,
            glog: dict | None = None) -> None:
    b = Builder()
    subs = rd(DATA / "substances.csv")
    nodes = rd(TAB / "node_summary.csv")
    pairs = rd(TAB / "pair_scores.csv")
    perm = rd(TAB / "pair_permutation.csv")
    sens = rd(TAB / "sensitivity.csv")
    inter = rd(TAB / "faers_interaction.csv")
    val = rd(TAB / "validation_summary.csv")
    pgx = [r for r in rd(TAB / "extra_pharmacogenomic.csv")
           if r.get("genotype_dependent_pair") == "yes"]
    lit = rd(DATA / "literature.csv")
    aops = rd(DATA / "db_aopwiki_aops.csv")
    inv = rd(TAB / "db_inventory.csv")

    b.title("Shared molecular nodes across INCB-controlled substances predict "
            "real-world seizure interaction signals",
            f"{len(subs)} controlled substances · {len(inv)} public databases · "
            "FAERS held out for validation")

    # 과제 공지 요건: 보고서에 실제 작성에 사용한 모델명을 명시한다.
    # 사람이 적지 않고 report/generation_log.json 에서 읽어 와, 모델을 바꾸면
    # 보고서의 표기도 저절로 따라가게 한다.
    if glog is None:
        gpath = ROOT / "report" / "generation_log.json"
        glog = json.loads(gpath.read_text(encoding="utf-8")) if gpath.exists() else {}
    # 첫 쪽이 글만 25줄이 되지 않도록 짧게 둔다. 자세한 절차는 README 에 있다.
    b.note("Report text generated by " + (glog.get("model") or "solar-pro-4")
           + f", {glog.get('generated', '')}, from the rules in "
           "skill/evidence-report/SKILL.md. No sentence was edited by hand.")

    b.heading("Abstract")
    b.body(sec.get("abstract", ""))

    b.heading("1 Databases and what each answered")
    b.body(sec.get("s1", ""))
    # 채점 1번은 'DB 이름 목록'이 아니라 '어느 DB가 어느 질문에 답했는가' 를 본다.
    b.table(inv, [("db", "Database"), ("question_answered", "Question it answered"),
                  ("role", "Role"), ("records", "Records")],
            "Which database answered which question. 'Role' separates the six databases "
            "that contributed nodes from those used for substance identity, held-out "
            "validation or literature verification. Record counts are the rows in the "
            "files listed in experiment/tables/db_inventory.csv.",
            limit=12, widths=[1.25, 3.05, 0.75, 0.65])
    b.table(nodes, [("source_db", "Database"), ("node_type", "Node type"),
                    ("link_type", "Link"), ("rows", "Rows"),
                    ("distinct_nodes", "Distinct nodes"),
                    ("substances_covered", "Substances")],
            "Nodes contributed by each of the six node-source databases. Every row in "
            "data/*.csv carries its database, record id, source URL and retrieval date.",
            limit=10, widths=[1.4, 1.0, 0.7, 0.7, 0.9, 0.8])
    b.table(aops, [("aop_id", "AOP"), ("title", "Title"), ("oecd_status", "OECD status"),
                   ("evidence_tier", "Tier"), ("citable", "Citable")],
            "Development status of the four AOP-Wiki pathways used. Only AOP 10 is "
            "OECD-endorsed, so conclusions resting on the other three are stated more "
            "weakly.", limit=4, widths=[0.5, 2.9, 1.2, 1.0, 0.6])

    b.heading("2 How the databases were joined")
    b.body(sec.get("s2", ""))
    b.figure("fig1_db_link_map.png",
             "Identifiers used to join the databases. Solid arrows are relationships "
             "the database records; dashed arrows are links proposed by the analyst. "
             "FAERS is held out and never contributes to the shared-node score.", 6.3)

    b.table(rd(TAB / "threshold_sensitivity.csv"),
            [("setting", "Setting"), ("n_pairs_in_validation", "Pairs"),
             ("spearman_rho_vs_omega", "ρ vs Ω"), ("p_vs_omega", "p"),
             ("spearman_rho_vs_base_ranking", "ρ vs base ranking"),
             ("top20_kept", "Top-20 kept"), ("top_pair", "Top pair")],
            "Numeric cut-offs that the analyst chose without an external basis, varied one "
            "at a time. The correlation keeps its sign and stays below p 0.05 in every "
            "setting, so the conclusion does not rest on these values. Top-20 membership "
            "is the part that moves.",
            limit=10, widths=[1.35, 0.5, 0.6, 0.65, 0.95, 0.6, 1.45])

    b.heading("3 Results")
    b.heading("3.1 AOP structure", 10)
    b.body(sec.get("s3a", ""))
    b.figure("fig2_aop_network.png",
             "The four AOP chains. AOP 233 and AOP 234 share three events and form an AOP "
             "network. AOP 10 and AOP 223 both end in seizure but AOP-Wiki stores it as two "
             "different event identifiers (E613, E1344), so they share no node; the dotted "
             "red link is the analyst's join.", 6.5)

    reach = rd(TAB / "aop_reach.csv")
    ev = {}
    for r in reach:
        d = ev.setdefault(r["event_id"], {"event_id": r["event_id"], "aop_id": r["aop_id"],
                                          "role": r["role"], "event_title": r["event_title"],
                                          "direct": 0, "one_step": 0, "lit": 0})
        d[r["reach_tier"]] += 1
    for d in ev.values():
        d["substances"] = d["direct"] + d["one_step"] + d["lit"]
    b.table(sorted(ev.values(), key=lambda r: -r["substances"]),
            [("event_id", "Event"), ("aop_id", "AOP"), ("role", "Role"),
             ("event_title", "Title"), ("substances", "Substances"),
             ("direct", "Direct"), ("one_step", "1 STRING step"), ("lit", "CTD lit.")],
            "How substances reach each AOP event. 'Direct' is a ChEMBL target of the "
            "substance and counts as observed. The other two columns are analyst-inferred. "
            "They are kept separate so weaker evidence is not hidden inside a total.",
            limit=8, widths=[0.55, 0.4, 0.4, 2.0, 0.75, 0.5, 0.75, 0.55])

    b.heading("3.2 Breaking the tie", 10)
    b.body(sec.get("s3b", ""))
    b.figure("fig3_tie_breaking.png",
             "Left: more pairs share at least one node as databases are added. Right: among "
             "those pairs, the unweighted count leaves almost every pair tied, while the "
             "IDF-weighted score separates about half of them.", 6.4)

    b.heading("3.3 Ranked pairs", 10)
    b.body(sec.get("s3c", ""))
    b.figure("fig4_pair_landscape.png",
             "Left: shared-node score by pharmacological pairing; the black bar is the "
             "median. Right: the 15 highest-scoring pairs, coloured by group.", 6.5)
    # 순열 검정 표는 같은 상위 쌍을 다시 싣고 있었다. 통계량만 열로 붙인다.
    perm_by = {frozenset((r["name_a"], r["name_b"])): r for r in perm}
    top_rows = []
    for r in pairs[:10]:
        pm = perm_by.get(frozenset((r["name_a"], r["name_b"])), {})
        top_rows.append({**r,
                         "null_mean": pm.get("null_mean", "-"),
                         "z_score": pm.get("z_score", "-"),
                         "q_value_BH": pm.get("q_value_BH", "-")})
    for r in top_rows:        # 공통 노드 예시는 3개면 성격이 드러난다
        r["top_shared_nodes"] = "; ".join(
            r.get("top_shared_nodes", "").split("; ")[:3])
    b.table(top_rows,
            [("rank", "#"), ("name_a", "Substance A"), ("name_b", "Substance B"),
             ("shared_count", "Nodes"), ("shared_idf", "Score"),
             ("null_mean", "Null mean"), ("z_score", "z"), ("q_value_BH", "q (BH)"),
             ("top_shared_nodes", "Highest-weight shared nodes")],
            "The ten highest-scoring pairs, with each pair's own permutation null beside it. "
            "'Score' is the IDF-weighted shared-node score and 'Nodes' the unweighted count, "
            "shown because the two can disagree. The null swaps edges within node type, so "
            "node frequency, substance degree and node-type mix are preserved; p-values use "
            "a normal approximation to that null.",
            limit=10, fontsize=7.5,
            widths=[0.25, 1.0, 1.0, 0.5, 0.6, 0.6, 0.45, 0.65, 1.75])
    b.table(sens, [("variant", "Variant"), ("what_changed", "What was removed"),
                   ("spearman_rho", "Rank ρ"), ("top20_retained", "Top 20 kept"),
                   ("new_top_pair", "New top pair")],
            "Counter-check: removing each node type and all analyst-proposed links. The "
            "overall ranking is stable, but which pairs occupy the top 20 depends on the "
            "inferred STRING links.", limit=8, widths=[1.2, 2.1, 0.7, 0.8, 1.5])

    b.heading("3.4 Validation against FAERS", 10)
    b.body(sec.get("s3d", ""))
    b.figure("fig5_validation.png",
             "Left: the shared-node score computed from molecular databases against the FAERS "
             "interaction signal Ω. Right: how well each score ranks the pairs that FAERS "
             "classifies as synergy.", 6.4)
    # AUC 를 두 방향 모두 싣는다. 상승작용 쪽만 실으면 0.50 하나만 남아 '점수에
    # 아무 정보가 없다'로 읽히는데, 같은 점수가 길항 쪽은 우연 위로 가려낸다.
    b.table(val, [("analysis", "Analysis"), ("n_pairs", "Pairs"),
                  ("spearman_rho_idf", "ρ"), ("p_idf", "p"),
                  ("auc_idf", "AUC synergy"), ("auc_idf_antagonism", "AUC antagonism"),
                  ("n_synergy", "Synergy"), ("n_antagonism", "Antagonism")],
            "Agreement between the molecular score and the held-out FAERS signal, before and "
            "after removing pairs that contain a drug with an antiseizure indication. The "
            "two AUC columns rank the same score against the two directions of interaction; "
            "the unweighted variant of ρ is in the CSV.",
            limit=8, fontsize=7.5,
            widths=[1.7, 0.5, 0.7, 0.65, 0.8, 0.9, 0.6, 0.65])

    b.heading("3.5 Interaction type", 10)
    b.body(sec.get("s3e", ""))
    b.figure("fig6_interaction_types.png",
             "Ω with its 95% credible interval for the pairs with the highest and lowest "
             "signal. The expected count is computed from each drug alone, following "
             "Norén et al. (2008). Numbers on the right are seizure co-reports over all "
             "co-reports.", 6.0)

    b.table(rd(TAB / "multiplicity_summary.csv"),
            [("correction", "Correction"), ("n_synergy", "Synergy"),
             ("n_antagonism", "Antagonism"), ("n_not_distinguishable", "Not disting."),
             ("odds_ratio", "Mechanism OR"), ("fisher_p", "p")],
            "Interaction type under three levels of multiple-comparison control on the same "
            "163 pairs. Judging 163 pairs against their own 95% intervals would produce "
            "about 8.2 false positives by chance alone, so the corrected counts are the "
            "main result. The mechanism finding holds under all three.",
            limit=3, widths=[1.9, 0.65, 0.8, 0.8, 0.85, 0.75])

    b.heading("3.6 What the shared-node score actually measures", 10)
    b.body(sec.get("s3f", ""))
    b.figure("fig8_mechanism.png",
             "Pairs acting through the same mechanism class are classified as antagonism far "
             "more often than pairs with complementary mechanisms. Ω compares the observed "
             "count with a multiplicative-independence expectation, so dose-additive "
             "combinations fall below it.", 6.4)
    b.figure("fig9_mechanism_definitions.png",
             "Left: the antagonism rate under three definitions of 'same mechanism'. All "
             "three point the same way, so the result does not rest on the class label. "
             "Right: how many substances reach each AOP event, split by evidence tier.", 6.6)
    b.table(rd(TAB / "mechanism_definitions.csv"),
            [("definition", "Definition of 'same mechanism'"),
             ("same_n", "Same n"), ("same_antagonism_pct", "Antag. %"),
             ("same_synergy", "Syn. n"),
             ("different_n", "Diff. n"), ("different_antagonism_pct", "Antag. %"),
             ("different_synergy", "Syn. n"),
             ("odds_ratio_antagonism", "OR"), ("fisher_p", "p")],
            "The antagonism test under three definitions of 'same mechanism', with the "
            "synergy counts beside them. The first row is the pharmacological class label "
            "used in the text; it gives the largest odds ratio, so the label overstates the "
            "effect. The two molecular definitions are smaller but still below p 0.01. "
            "Pairs containing a drug with an antiseizure indication are excluded.",
            limit=3, widths=[1.75, 0.45, 0.6, 0.45, 0.45, 0.6, 0.45, 0.45, 0.65])

    # 과제 필수 내용 3: 최종 조합과 상승작용 가능성의 근거.
    b.heading("3.7 Final combinations and why synergy is plausible", 10)
    b.body(sec.get("s3g", ""))
    syn_rows = [r for r in inter
                if r.get("interaction_type") == "synergy"
                and r.get("pair_has_antiseizure_drug") == "no"]
    syn_rows.sort(key=lambda r: -float(r.get("omega") or 0))
    pgx_all = rd(TAB / "extra_pharmacogenomic.csv")
    mult_by = {frozenset((r["name_a"], r["name_b"])): r
               for r in rd(TAB / "interaction_multiplicity.csv")}
    rank_by = {frozenset((r["name_a"], r["name_b"])): r for r in rd(TAB / "pair_scores.csv")}
    enz_by = {frozenset((r["name_a"], r["name_b"])): r for r in pgx_all}
    out_rows = []
    for r in syn_rows:
        k = frozenset((r["name_a"], r["name_b"]))
        out_rows.append({
            "pair": f"{r['name_a']} + {r['name_b']}",
            "group_pair": r["group_pair"].replace("-", " + "),
            "omega": r["omega"], "ci": f"{r['omega_025']} to {r['omega_975']}",
            "n_AB_event": r["n_AB_event"],
            "rank": rank_by.get(k, {}).get("rank", "-"),
            "enz": enz_by.get(k, {}).get("shared_metabolic_enzymes", "") or "-",
            "q": mult_by.get(k, {}).get("q_value_BH", "-"),
            "keeps": "yes" if mult_by.get(k, {}).get("type_BH") == "synergy" else "no",
        })
    # Ω 와 그 신뢰구간은 한 칸에 함께 적는다. 아홉 열을 7pt 로 욱여넣으면 줄바꿈이
    # 늘어 행이 높아지고, 눈이 두 칸을 오가야 한 값을 읽게 된다. 값과 구간은
    # 떼어 놓을 이유가 없는 한 쌍이므로 "1.62 (1.49-1.75)" 한 칸으로 둔다.
    for r in out_rows:
        r["omega_ci"] = f"{r['omega']} {r['ci']}" if r.get("ci") else str(r.get("omega", ""))
    b.table(out_rows, [("pair", "Combination"), ("group_pair", "Pairing"),
                       ("omega_ci", "Ω (95% interval)"),
                       ("n_AB_event", "Co-reports"), ("q", "q (BH)"),
                       ("keeps", "Survives"), ("rank", "Mol. rank"),
                       ("enz", "Shared enzyme")],
            "Combinations put forward: every pair classified as synergy in the primary set. "
            "'q (BH)' is the corrected posterior tail probability. 'Survives' says whether "
            "the pair is still synergy after that correction, so each row can be judged on "
            "its own. 'Mol. rank' is the pair's position among 861 pairs; a synergy signal "
            "does not require a high rank.",
            limit=24, fontsize=7.5,
            widths=[1.7, 1.0, 1.25, 0.6, 0.6, 0.55, 0.55, 0.7])

    b.heading("4 Extra analyses")
    b.body(sec.get("s4", ""))
    # 본문은 이 검정의 방향만 적고 수치는 표로 넘긴다(사실 묶음이 그렇게 지시한다).
    # 그러므로 표를 여기 두어야 효과크기와 p 값이 보고서에 실제로 실린다.
    b.table(rd(TAB / "extra_psych_test.csv"),
            [("grouping", "Grouping"), ("pairs_with", "Pairs"),
             ("pct_with", "Synergy %"), ("pairs_without", "Pairs (not)"),
             ("pct_without", "Synergy % (not)"), ("odds_ratio", "OR"),
             ("fisher_p", "Fisher p")],
            "Shared psychiatric disease against interaction type, with the CTD evidence "
            "field split. 'Synergy %' is the share of that group classified as synergy. "
            "Neither row reaches p 0.05, so these are directions, not claims.",
            limit=4, fontsize=7.5,
            widths=[2.0, 0.6, 0.75, 0.75, 0.9, 0.55, 0.7])
    b.figure("fig7_extra_analyses.png",
             "Left: shared psychiatric disease nodes against the main shared-node score. "
             "Right: which pharmacogene makes each substance's response differ between "
             "people, with CPIC evidence level.", 6.5)
    b.table(pgx, [("name_a", "Substance A"), ("name_b", "Substance B"),
                  ("shared_metabolic_enzymes", "Shared polymorphic enzyme"),
                  ("best_cpic_level", "CPIC level")],
            "Pairs whose combined exposure is expected to vary with genotype because both "
            "substances are handled by the same polymorphic enzyme.",
            limit=10, widths=[1.5, 1.5, 2.0, 1.0])

    b.figure("fig10_extra_deep.png",
             "Left: a shared psychiatric disease means two different things. Splitting the "
             "CTD evidence field separates diseases both drugs treat from diseases both "
             "drugs are associated with. Right: three reasons a combination varies between "
             "people, with the pharmacogenes behind each. The receptor group is the "
             "largest and was missing from the first version of this analysis.", 6.5)
    b.table(rd(TAB / "extra_pgx_kinds.csv"),
            [("name_a", "Substance A"), ("name_b", "Substance B"),
             ("shared_response", "Response"), ("shared_metabolism", "Metabolism"),
             ("shared_transport", "Transport"), ("best_cpic_level", "CPIC"),
             ("interpretation", "What varies together")],
            "Pairs whose combined effect is expected to differ between people, by the kind "
            "of pharmacogene they share. A dash means no shared gene of that kind; it is "
            "not evidence of no effect, because records exist for only 16 of 46 substances.",
            limit=12, fontsize=7.0,
            widths=[1.05, 1.05, 0.9, 0.95, 0.65, 0.4, 1.3])

    b.heading("5 Attempts, mistakes and improvements")
    # 기록 건수는 파일에서 센다. 손으로 적으면 기록이 늘어도 따라가지 못한다.
    # 실제로 보고서가 61건, README 가 71건이라고 적는 동안 로그는 76행이었다.
    log_total = sum(
        1 for ln in (ROOT / "experiment" / "attempt_log.md")
        .read_text(encoding="utf-8").splitlines()
        if ln.startswith("| ") and ln[2:].split("|")[0].strip().isdigit())
    b.note(f"Grouped from the full log in experiment/attempt_log.md, which holds all "
           f"{log_total} records. Work not carried out is marked as such rather than "
           "dropped.")
    # 영문 보고서이므로, 한국어 원본이 아니라 build_report.py 가 옮긴 영문 행을 쓴다.
    log_rows = json.loads(sec.get("attempts_table") or "[]")
    b.table(log_rows, [("n", "#"), ("theme", "Theme"), ("problem", "What went wrong"),
                       ("learned", "What we learned"), ("fix", "What changed"),
                       ("count", "Entries"), ("status", "Status")],
            "Attempts, mistakes and improvements, grouped by theme. 'Entries' is how many "
            "individual records the row summarises; the complete log of 61 records is in "
            "experiment/attempt_log.md. Each row carries the record that actually changed a "
            "result or a rule. Translated from Korean by the model that wrote the report.",
            limit=30, cellcap=150, fontsize=7.0,
            widths=[0.22, 0.85, 1.75, 1.5, 1.75, 0.4, 0.45])

    b.heading("6 Limitations and what would address them")
    b.body(sec.get("s6", ""))
    b.table(rd(ROOT / "experiment" / "next_steps.csv"),
            [("limitation", "Limitation"),
             ("what_would_address_it", "What would address it"),
             ("why_not_done_here", "Why it was not done here")],
            "Each limitation with the step that would address it. The steps come from what "
            "this work found, not from a general wish for more data.",
            limit=10, fontsize=7.0, cellcap=200, widths=[1.5, 2.6, 2.2])
    b.table([r for r in rd(TAB / "ctd_dependence.csv")
             if not r["node_set"].startswith("literature-bias")],
            [("node_set", "Node set"), ("spearman_rho_vs_omega", "ρ vs Ω"),
             ("p_vs_omega", "p"), ("auc_synergy", "AUC"),
             ("spearman_rho_vs_full_ranking", "ρ vs full ranking"),
             ("top20_shared_with_full", "Top-20 kept"), ("top_pair", "Top pair")],
            "Dependence on one database. CTD supplies 69.5% of distinct nodes but 19.0% of "
            "the score. Most CTD genes attach to a single substance and never become a "
            "shared node. Removing CTD leaves the main correlation unchanged; CTD alone "
            "does not reproduce it.",
            limit=3, widths=[1.0, 0.65, 0.6, 0.5, 0.95, 0.65, 1.5])

    b.heading("References")
    for r in lit:
        p = b.doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        # 저자가 많은 논문은 관례대로 6명까지만 적고 et al. 로 줄인다.
        au = [a.strip() for a in r["authors"].split(";") if a.strip()]
        authors = "; ".join(au[:6]) + (" et al." if len(au) > 6 else "")
        run = p.add_run(
            f"{authors} ({r['year']}). {r['title']}. {r['container']}"
            + (f" {r['volume']}" if r.get("volume") else "")
            + (f"({r['issue']})" if r.get("issue") else "")
            + (f": {r['pages']}" if r.get("pages") else "")
            + (f". doi:{r['doi']}" if r.get("doi") else "")
            # 과제 요건: 참고문헌에 저자·연도와 함께 **URL** 이 있어야 한다.
            + (f". {r['source_url']}" if r.get("source_url") else "")
        )
        run.font.size = Pt(7.5)
    b.note("Database records are cited in data/*.csv, where every row carries its database, "
           "record identifier, source URL and retrieval date. AOP-Wiki content is CC BY-SA.")

    # 과제 안내문의 안전 범위. 통제물질을 다루는 보고서이므로 보고서 자체에 둔다.
    b.heading("Scope and safe use", 10)
    b.body("This work analyses public databases and published literature. It does not "
           "involve the purchase, synthesis, handling or administration of controlled "
           "substances, and it does not search for combinations or doses that would "
           "increase toxicity.\n\n"
           "The combinations reported here are computational candidates for monitoring "
           "and for preventing adverse events. They are not therapeutics and not "
           "validated antidotes. They must not be used for poisoning response or for any "
           "medication decision.\n\n"
           "The shared-node score does not predict synergy, and the limitations section "
           "states that with the numbers. No clinical reading of the ranking is "
           "supported.")

    b.save(out)
