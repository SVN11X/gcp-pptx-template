"""A terminal line that continues the command above, after a trailing backslash, shows no prompt."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, render, shapes, slide_of  # noqa: E402

terminal = {"tipo": "concepto_visual", "titular": "Un comando largo se parte con una barra al final",
            "visual": {"titulo": "Cloud Shell", "terminal": [
                "# 1. Da el rol a la cuenta",
                "gcloud iam service-accounts add-iam-policy-binding app \\",
                "    --role=roles/iam.workloadIdentityUser",
                "gcloud services enable run.googleapis.com"]},
            "pasos": [{"titulo": "Rol", "detalle": "La cuenta recibe el rol.", "icono": "badge"},
                      {"titulo": "API", "detalle": "Se activa el servicio.", "icono": "cloud"}]}
prs, rep = render([terminal])
assert_clean(rep)
code = shapes(slide_of(prs, 1), "Terminal code")[0]
paras = [p.text for p in code.text_frame.paragraphs]
assert paras[0].startswith("# 1."), paras
assert paras[1].startswith("$ gcloud iam"), paras
assert not paras[2].lstrip().startswith("$"), f"the continuation line shows a prompt: {paras[2]!r}"
assert paras[3].startswith("$ gcloud services"), paras
print("terminal continuation OK")
