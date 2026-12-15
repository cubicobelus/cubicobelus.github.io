"""Render tools/preview.html to preview.jpg (the site's 1200x630 link preview).

Needs Microsoft Edge (Windows) and Pillow. Run from anywhere: python tools/make_preview.py
"""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

with tempfile.TemporaryDirectory() as tmp:
    png = Path(tmp) / "preview.png"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", "--window-size=1200,630",
                    "--virtual-time-budget=8000", "--screenshot=" + str(png),
                    (ROOT / "tools" / "preview.html").as_uri()],
                   check=True, capture_output=True, timeout=120)
    Image.open(png).convert("RGB").save(ROOT / "preview.jpg", quality=86, optimize=True)
print("wrote preview.jpg")
