"""Turns diagrams/*.svg into PNG (2x) using headless Microsoft Edge (or Chrome).

Run:  python render.py
"""
import glob
import os
import re
import shutil
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    shutil.which("msedge") or "", shutil.which("google-chrome") or "", shutil.which("chromium") or "",
]


def browser():
    for b in BROWSERS:
        if b and os.path.exists(b):
            return b
    raise SystemExit("No Edge or Chrome found to render the diagrams.")


def main():
    exe = browser()
    profile = tempfile.mkdtemp(prefix="md2docx-")
    for svg_path in sorted(glob.glob(os.path.join(HERE, "diagrams", "*.svg"))):
        svg = open(svg_path, encoding="utf-8").read()
        w, h = (int(v) for v in re.search(r'width="(\d+)" height="(\d+)"', svg).groups())
        html = os.path.join(profile, "page.html")
        with open(html, "w", encoding="utf-8") as f:
            f.write(f"<!doctype html><html><body style='margin:0;background:#fff'>{svg}</body></html>")
        png = svg_path[:-4] + ".png"
        subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={profile}", "--force-device-scale-factor=2",
                        f"--window-size={w},{h}", f"--screenshot={png}",
                        "file:///" + html.replace("\\", "/")],
                       check=True, capture_output=True, timeout=60)
        print("rendered", os.path.basename(png), f"({w}x{h} at 2x)")
    shutil.rmtree(profile, ignore_errors=True)


if __name__ == "__main__":
    main()
