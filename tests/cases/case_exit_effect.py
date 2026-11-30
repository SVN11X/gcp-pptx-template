"""Check the exit effect of pptx_motion and the exit reading of the lint."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from pptx import Presentation  # noqa: E402
from pptx.util import Inches  # noqa: E402

import pptx_motion as pm  # noqa: E402
import ux_lint  # noqa: E402

P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
prs = Presentation()
slide = prs.slides.add_slide(prs.slide_layouts[6])
a = slide.shapes.add_textbox(Inches(1), Inches(1), Inches(2), Inches(1))
b = slide.shapes.add_textbox(Inches(1), Inches(3), Inches(2), Inches(1))
pm.set_slide_animations(slide, [
    {"shapes": [a], "effect": "fade", "trigger": "click"},
    {"shapes": [b], "effect": "fade", "trigger": "click"},
    {"shapes": [a], "effect": "fade_out", "trigger": "after"},
])
assert pm._effect_ms("fade_out") == 400, pm._effect_ms("fade_out")
exits = [c for c in slide._element.iter(f"{P}cTn") if c.get("presetClass") == "exit"]
assert len(exits) == 1, "one exit effect expected"
ex = exits[0]
assert ex.get("presetID") == "10" and ex.get("nodeType") == "afterEffect", ex.attrib
eff = ex.find(f".//{P}animEffect")
assert eff is not None and eff.get("transition") == "out" and eff.get("filter") == "fade"
hidden = [s for s in ex.iter(f"{P}set") if s.find(f".//{P}strVal").get("val") == "hidden"]
assert hidden, "the exit must set style.visibility to hidden at its end"
grps = [(c.find(f".//{P}spTgt").get("spid"), c.get("grpId")) for c in slide._element.iter(f"{P}cTn") if c.get("presetClass")]
assert len(grps) == len(set(grps)), f"repeated build group: {grps}"
appear, problems = ux_lint.timeline(slide)
assert not problems, problems
assert appear[a.shape_id] == 1 and appear[b.shape_id] == 2, appear
gone = ux_lint.disappear(slide)
assert gone == {a.shape_id: 2}, gone
print("exit effect OK")
