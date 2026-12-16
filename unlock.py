"""unlock.py - save a copy of a PDF without its usage restrictions (print / copy / edit flags).

    python unlock.py file.pdf [more.pdf ...] [--password PW] [--out-dir DIR]

* Works on PDFs that open without a password (the restrictions are only flags). A PDF that needs a password to
  open is opened only with the password you give; this tool never guesses passwords.
* The original is never changed and an existing file is never overwritten (name_unlocked.pdf, name_unlocked_2.pdf ...).
* Use it on documents you own or are allowed to modify.
"""
import argparse
import pathlib
import sys

import pikepdf


def unlocked_path(src: pathlib.Path, out_dir) -> pathlib.Path:
    folder = pathlib.Path(out_dir) if out_dir else src.parent
    folder.mkdir(parents=True, exist_ok=True)
    out, n = folder / f"{src.stem}_unlocked.pdf", 2
    while out.exists():
        out = folder / f"{src.stem}_unlocked_{n}.pdf"
        n += 1
    return out


def unlock(src: pathlib.Path, password: str = "", out_dir=None) -> pathlib.Path:
    out = unlocked_path(src, out_dir)
    try:
        pdf = pikepdf.open(src, password=password)
    except pikepdf.PasswordError:
        if not password:
            raise
        try:
            pdf = pikepdf.open(src, password="")       # a PDF without an open-password opens anyway; your password just was not needed
        except pikepdf.PasswordError:
            raise pikepdf.PasswordError("the password you gave does not open this PDF")
    with pdf:
        pdf.save(out)                                  # saved without encryption = without restrictions
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Remove usage restrictions from PDFs you own.")
    ap.add_argument("files", nargs="+", help="PDF file(s)")
    ap.add_argument("--password", default="", help="the password, only for PDFs that need one to open")
    ap.add_argument("--out-dir", default=None, help="where to save (default: next to each original)")
    a = ap.parse_args(argv)
    failed = 0
    for f in a.files:
        src = pathlib.Path(f)
        try:
            print(f"OK   {src.name} -> {unlock(src, a.password, a.out_dir)}")
        except pikepdf.PasswordError as e:
            failed += 1
            print(f"SKIP {src.name}: {e if str(e).startswith('the password') else 'needs a password to open (use --password; this tool does not guess)'}")
        except (OSError, pikepdf.PdfError) as e:
            failed += 1
            print(f"FAIL {src.name}: {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
