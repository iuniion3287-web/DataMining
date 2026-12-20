"""제출 보고서를 PDF 로 바탕화면에 내보낸다.

**저장소에 들어 있는 `report/report.pdf` 를 그대로 복사하는 것이 기본 동작이다.**
변환하지 않는다. 누가 어디서 실행해도 바이트까지 같은 파일이 나와야 하기 때문이다.

DOCX 를 그때그때 변환하면 같은 파일이 나오지 않는다. 실제로 확인한 것이다.
- 같은 PC 에서 같은 Word 로 두 번 변환해도 바이트가 다르다. PDF 안에 변환 시각과
  문서 ID 가 박히기 때문이다(2,225,564 바이트 중 182 바이트).
- Word 가 없는 PC 는 LibreOffice 로 넘어가는데, 조판 엔진이 다르므로 쪽 나눔이
  달라질 수 있다. 실측한 16쪽이 16쪽이라는 보장이 사라진다.
- `docx2pdf` 도 결국 Word 를 부르므로 Word 없는 환경에서는 소용이 없다.

그래서 완성된 PDF 를 저장소에 함께 넣어 두고, 여기서는 복사만 한다.
변환기가 하나도 없는 환경에서도 동작하고, 결과가 환경에 좌우되지 않는다.

저장소의 PDF 가 없을 때만 DOCX 를 변환한다(Word -> LibreOffice -> docx2pdf).
그 경우에는 쪽 나눔이 다를 수 있다고 알린다.

    python report/export_pdf.py
    python report/export_pdf.py --out "D:/어딘가/보고서.pdf"
    python report/export_pdf.py --rebuild    # DOCX 에서 다시 변환하고 PDF 를 갱신한다

바탕화면을 찾지 못하면 report/ 아래에 둔다.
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
MASTER_PDF = ROOT / "report" / "report.pdf"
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


def md5(p: Path) -> str:
    import hashlib
    h = hashlib.md5()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", default=str(DEFAULT_DOCX))
    ap.add_argument("--out", default=None, help="PDF 경로. 생략하면 바탕화면")
    ap.add_argument("--rebuild", action="store_true",
                    help="저장소의 PDF 를 쓰지 않고 DOCX 에서 다시 변환한다")
    a = ap.parse_args()

    if a.out:
        dst = Path(a.out).resolve()
    else:
        base = desktop() or (ROOT / "report")
        dst = base / DEFAULT_NAME
    dst.parent.mkdir(parents=True, exist_ok=True)

    # 기본 경로: 저장소에 든 완성 PDF 를 그대로 복사한다. 환경에 좌우되지 않는다.
    if MASTER_PDF.exists() and not a.rebuild:
        shutil.copyfile(MASTER_PDF, dst)
        print(f"PDF 저장: {dst}  ({dst.stat().st_size:,} bytes)")
        print(f"  report/report.pdf 를 그대로 복사했다. MD5 {md5(dst)}")
        print("  어느 환경에서 실행해도 같은 파일이다. 변환기가 필요 없다.")
        return 0

    src = Path(a.docx).resolve()
    if not src.exists():
        print(f"보고서가 없다: {src}")
        return 1

    for fn in (by_word, by_soffice, by_docx2pdf):
        if fn(src, dst):
            print(f"PDF 저장: {dst}  ({dst.stat().st_size:,} bytes)")
            print(f"  DOCX 에서 변환했다. MD5 {md5(dst)}")
            if a.rebuild:
                shutil.copyfile(dst, MASTER_PDF)
                print(f"  report/report.pdf 도 갱신했다. 이 파일을 저장소에 커밋한다.")
            else:
                print("  주의: 저장소에 report/report.pdf 가 없어 변환했다.")
                print("  변환기에 따라 쪽 나눔이 달라질 수 있다. --rebuild 로 기준 PDF 를 만들어 커밋한다.")
            return 0

    print("PDF 변환기를 찾지 못했다. Word, LibreOffice, docx2pdf 중 하나가 필요하다.")
    print(f"DOCX 는 그대로 있다: {src}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
