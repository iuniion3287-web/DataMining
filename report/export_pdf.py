"""report/report.docx 를 PDF 로 내보낸다.

보고서를 다시 생성할 수 없는 환경(.env 없음)에서도 동작한다.
저장소에 들어 있는 report/report.docx 를 그대로 변환하기 때문이다.

기본 저장 위치는 바탕화면이다. 채점자가 저장소만 받아 실행해도
열어 볼 파일이 바탕화면에 바로 생기게 하려는 것이다.
바탕화면을 찾지 못하면 report/ 아래에 둔다.

    python report/export_pdf.py
    python report/export_pdf.py --out "D:/어딘가/보고서.pdf"

변환기는 Word -> LibreOffice -> docx2pdf 순으로 찾는다.
하나도 없으면 1 을 돌려주고 끝낸다. 파이프라인을 멈추지 않는다.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCX = ROOT / "report" / "report.docx"
DEFAULT_NAME = "데마_정채윤.pdf"


def desktop() -> Path | None:
    """바탕화면 경로. 한국어 Windows 와 OneDrive 이동을 함께 본다."""
    cands: list[Path] = []
    home = Path.home()
    one = os.environ.get("OneDrive") or os.environ.get("OneDriveConsumer")
    if one:
        cands += [Path(one) / "Desktop", Path(one) / "바탕 화면"]
    cands += [home / "Desktop", home / "바탕 화면", home / "바탕화면"]
    for c in cands:
        if c.is_dir():
            return c
    return None


def by_word(src: Path, dst: Path) -> bool:
    try:
        import win32com.client as win32  # type: ignore
    except Exception:
        return False
    app = None
    try:
        app = win32.Dispatch("Word.Application")
        app.Visible = False
        doc = app.Documents.Open(str(src), False, True)
        doc.ExportAsFixedFormat(str(dst), 17)  # 17 = wdExportFormatPDF
        doc.Close(0)
        return True
    except Exception as e:
        print(f"  Word 변환 실패: {e}")
        return False
    finally:
        if app is not None:
            try:
                app.Quit()
            except Exception:
                pass


def by_soffice(src: Path, dst: Path) -> bool:
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        return False
    try:
        subprocess.run(
            [exe, "--headless", "--convert-to", "pdf", "--outdir", str(dst.parent), str(src)],
            check=True, capture_output=True, timeout=300)
    except Exception as e:
        print(f"  LibreOffice 변환 실패: {e}")
        return False
    made = dst.parent / (src.stem + ".pdf")
    if made.exists() and made != dst:
        made.replace(dst)
    return dst.exists()


def by_docx2pdf(src: Path, dst: Path) -> bool:
    try:
        from docx2pdf import convert  # type: ignore
    except Exception:
        return False
    try:
        convert(str(src), str(dst))
    except Exception as e:
        print(f"  docx2pdf 변환 실패: {e}")
        return False
    return dst.exists()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", default=str(DEFAULT_DOCX))
    ap.add_argument("--out", default=None, help="PDF 경로. 생략하면 바탕화면")
    a = ap.parse_args()

    src = Path(a.docx).resolve()
    if not src.exists():
        print(f"보고서가 없다: {src}")
        return 1

    if a.out:
        dst = Path(a.out).resolve()
    else:
        base = desktop() or (ROOT / "report")
        dst = base / DEFAULT_NAME
    dst.parent.mkdir(parents=True, exist_ok=True)

    for fn in (by_word, by_soffice, by_docx2pdf):
        if fn(src, dst):
            size = dst.stat().st_size
            print(f"PDF 저장: {dst}  ({size:,} bytes)")
            return 0

    print("PDF 변환기를 찾지 못했다. Word, LibreOffice, docx2pdf 중 하나가 필요하다.")
    print(f"DOCX 는 그대로 있다: {src}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
