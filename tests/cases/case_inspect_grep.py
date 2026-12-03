"""Check that inspect_deck.py --grep prints one line per text box, table cell or note that matches, with its slide number."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[2]

with tempfile.TemporaryDirectory() as tmp:
    prs = Presentation()
    first = prs.slides.add_slide(prs.slide_layouts[6])
    box = first.shapes.add_textbox(Inches(1), Inches(1), Inches(4), Inches(1))
    box.name = "Body"
    box.text_frame.text = "alpha line\nbeta c02-egress-values"
    second = prs.slides.add_slide(prs.slide_layouts[6])
    grid = second.shapes.add_table(2, 2, Inches(1), Inches(1), Inches(4), Inches(1))
    grid.name = "Grid"
    grid.table.cell(1, 0).text = "gamma c03-runtime-sa"
    second.notes_slide.notes_text_frame.text = "speaker c01-runtime-identity"
    path = Path(tmp) / "deck.pptx"
    prs.save(str(path))

    def run(*args):
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "inspect_deck.py"), str(path), *args],
                              capture_output=True, text=True, encoding="utf-8", env=env)

    found = run("--grep", r"c0\d-[a-z-]+")
    assert found.returncode == 0, found.stderr
    assert found.stdout.strip().splitlines() == [
        "01 | Body | alpha line / beta c02-egress-values",
        "02 | Grid r1 c0 | gamma c03-runtime-sa",
        "02 | notes | speaker c01-runtime-identity",
    ], found.stdout

    only_second = run("--grep", "c0", "--slides", "2")
    assert only_second.stdout.strip().splitlines() == ["02 | Grid r1 c0 | gamma c03-runtime-sa", "02 | notes | speaker c01-runtime-identity"], only_second.stdout

    nothing = run("--grep", "zzzz")
    assert nothing.returncode == 0 and nothing.stdout.strip() == "", nothing.stdout
