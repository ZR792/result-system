"""Takes screenshots of SRMS pages for the presentation, using the demo data.

Pages are rendered through the Flask test client (no server needed), saved as HTML
with the local stylesheet linked by path, and photographed with headless Edge/Chrome.
Needs an internet connection for Bootstrap from the CDN.

Run:  python tools/pptx/shots.py
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools", "md2docx"))

from render import browser  # noqa: E402
from app import create_app  # noqa: E402
from models import Course, Offering  # noqa: E402
from seed import load_demo_data  # noqa: E402

OUT = os.path.join(HERE, "shots")
CSS = "file:///" + os.path.join(ROOT, "static", "style.css").replace("\\", "/")


def offering_id(app, code):
    with app.app_context():
        return Offering.query.join(Course).filter(Course.code == code).first().id


def main():
    os.makedirs(OUT, exist_ok=True)
    work = tempfile.mkdtemp(prefix="srms-shots-")
    app = create_app({"TESTING": True, "DEMO_MODE": True,
                      "SQLALCHEMY_DATABASE_URI": f"sqlite:///{os.path.join(work, 'shots.db')}"})
    with app.app_context():
        load_demo_data()
    c = app.test_client()
    se301, cs302l = offering_id(app, "SE301"), offering_id(app, "CS302L")

    def page(url):
        c.get(url)  # the first view shows (and uses up) the "Now viewing as" message
        html = c.get(url).get_data(as_text=True)
        return re.sub(r'href="/static/style\.css[^"]*"', f'href="{CSS}"', html)

    pages = {"login": page("/login")}
    c.post("/demo/switch/admin")
    pages["admin"] = page("/admin")
    c.post(f"/admin/offerings/{se301}/publish", headers={"Referer": "/admin"})
    c.post("/demo/switch/bilal")
    pages["teacher-marks"] = page(f"/teacher/offerings/{cs302l}/marks")
    c.post("/demo/switch/hamza")
    pages["student"] = page("/student")

    exe = browser()
    for name, html in pages.items():
        path = os.path.join(work, name + ".html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        png = os.path.join(OUT, name + ".png")
        subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars",
                        f"--user-data-dir={os.path.join(work, 'profile')}",
                        "--force-device-scale-factor=1.5", "--window-size=1440,900",
                        "--virtual-time-budget=4000", f"--screenshot={png}",
                        "file:///" + path.replace("\\", "/")],
                       check=True, capture_output=True, timeout=60)
        print("wrote", os.path.relpath(png, ROOT))


if __name__ == "__main__":
    main()
