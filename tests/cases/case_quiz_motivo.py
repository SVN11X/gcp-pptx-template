"""Quiz motivo: why each wrong option fails, inline on the answer slide or on an extra Descartes slide."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import assert_clean, box, clicks, expect_error, render, shapes, slide_of  # noqa: E402

short = {"tipo": "quiz", "titular": "¿Qué servicio reacciona a cada archivo nuevo?",
         "pregunta": "A team must process every new file in a bucket with the least operational effort. What should they do?",
         "alternativas": [{"letra": "A", "texto": "Use a Cloud Storage trigger.", "correcta": True},
                          {"letra": "B", "texto": "Poll the bucket from a VM.", "motivo": "Una VM sondeando gasta operación y cobra por estar encendida."},
                          {"letra": "C", "texto": "Run a cron job every hour.", "motivo": "Revisa solo cada hora, así que reacciona tarde."}],
         "explicacion": "El disparador despierta la función con cada archivo."}
long_opt = "Create a regional managed instance group behind an external load balancer and configure health checks, autoscaling and a custom startup script for every zone"
exam = {**short, "titular": "¿Cómo se despliega el servicio con menos operación?",
        "pregunta": "A company runs a stateless web service and wants automatic scaling, zero server management and a rollback path for every release. " * 3,
        "alternativas": [{"letra": "A", "texto": long_opt, "motivo": "Obliga a administrar las instancias, los chequeos y los scripts de arranque de cada zona uno por uno."},
                         {"letra": "B", "texto": long_opt.replace("regional", "zonal"), "motivo": "Una sola zona cae con ella y además exige administrar las máquinas y su escalado manualmente."},
                         {"letra": "C", "texto": "Deploy the container image to Cloud Run with traffic splitting between revisions.", "correcta": True},
                         {"letra": "D", "texto": long_opt.replace("regional", "global"), "motivo": "Un grupo global no existe para este caso y sigue siendo infraestructura que tendrías que operar tú."}]}

prs, rep = render([short])
assert_clean(rep)
q, a = slide_of(prs, 1), slide_of(prs, 2)
assert len(prs.slides) == 6, "short options keep the motivos inline, with no extra slide"
assert not shapes(q, "Why not"), "the question slide never shows a motivo"
assert len(shapes(a, "Why not ")) == 4
for k in ("B", "C"):
    opt = shapes(a, f"!!Quiz option box {k}")[0]
    why = shapes(a, f"Why not {k}")[0]
    assert why.top >= opt.top + opt.height, "the motivo sits under its option"
assert not shapes(a, "Why not A"), "the correct option has no motivo"

prs, rep = render([exam])
slides = list(prs.slides)
names = [[x.name for x in s.shapes] for s in slides]
quiz_slides = [s for s, n in zip(slides, names) if any(m.startswith("Why not") or m.startswith("!!Quiz option") or m.startswith("!!Quiz source stem") for m in n)]
disc = [s for s in slides if any(x.name.startswith("Why not B") for x in s.shapes) and not any(x.name.startswith("Quiz explanation") for x in s.shapes)]
assert len(disc) == 1, "the long options go to an extra Descartes slide"
ds = disc[0]
assert [x.text_frame.text for x in shapes(ds, "Why not ") if x.has_text_frame and x.text_frame.text] and len(shapes(ds, "Why not A")) == 1
assert not shapes(ds, "Why not C"), "the correct option has no motivo"
idx = slides.index(ds)
assert any(x.name.startswith("Quiz explanation") for x in slides[idx - 1].shapes), "the Descartes slide comes right after the answer slide"
assert not any(x.name.startswith("Why not") for s in slides[:idx - 1] for x in s.shapes), "no motivo before the answer slide"
assert not any(x.name.startswith("Why not") for x in slides[idx - 1].shapes), "the answer slide stays without motivos"
back = [x for x in ds.shapes if x.click_action.target_slide is not None]
qi = next(i for i, s in enumerate(slides) if any(x.name.startswith("!!Quiz source stem") for x in s.shapes))
assert back and back[0].click_action.target_slide.slide_id == slides[qi].slide_id, "Ver pregunta points to the question"
ap = clicks(ds)
rows = [shapes(ds, f"Why not {k}")[0] for k in "ABD"]
assert all(ap.get(r.shape_id, 0) >= 1 for r in rows) and len({ap[r.shape_id] for r in rows}) == 3, "one row per click"
for r in rows:
    assert box(r)[3] <= 6.45, "inside the slide"

# Four very long options with 30-word motivos need two Descartes slides, filled in option order
words30 = ("Esta alternativa falla porque obliga a administrar servidores, parches y escalado manual, no reparte el tráfico entre revisiones, no permite volver atrás con rapidez y deja al equipo con trabajo operativo que el enunciado pide evitar.")
assert len(words30.split()) >= 30
huge = " ".join([long_opt] * 2)
many = {**exam, "alternativas": [{"letra": k, "texto": huge, "motivo": words30} for k in "ABD"] + [{"letra": "C", "texto": "Deploy to Cloud Run.", "correcta": True}, {"letra": "E", "texto": huge, "motivo": words30}]}
prs, rep = render([many])
assert_clean(rep)
slides = list(prs.slides)
disc = [s for s in slides if any(x.name.startswith("Why not") for x in s.shapes) and not any(x.name.startswith("Quiz explanation") for x in s.shapes)]
assert len(disc) == 2, "four long options with long motivos need two slides"
letters = [sorted(x.name.rsplit(" ", 1)[1] for x in s.shapes if x.name.startswith("Why not ") and x.has_text_frame and x.text_frame.text) for s in disc]
assert letters == [["A", "B"], ["D", "E"]] or letters[0] + letters[1] == ["A", "B", "D", "E"], letters
assert all(any(x.has_text_frame and "de 2)" in x.text_frame.text for x in s.shapes) for s in disc), "titled (1 de 2) and (2 de 2)"
qi = next(i for i, s in enumerate(slides) if any(x.name.startswith("!!Quiz source stem") for x in s.shapes))
for s in disc:
    link = [x for x in s.shapes if x.click_action.target_slide is not None]
    assert link and link[0].click_action.target_slide.slide_id == slides[qi].slide_id, "Ver pregunta points to the question"
    ap = clicks(s)
    assert len({ap[shapes(s, f"Why not {k}")[0].shape_id] for k in letters[disc.index(s)]}) == len(letters[disc.index(s)]), "one row per click"

# Image options: the image is replaced by a label with the letter when it does not fit
IMG = "assets/photos/collected/wikimedia-tnw-con-eu15-eric-brewer-scientist-2.jpg"
imgs = {**exam, "alternativas": [{"letra": k, "texto": "", "imagen": IMG, "motivo": "Este diagrama usa una sola zona y exige operar las máquinas a mano, sin escalado automático ni plan de vuelta atrás."} for k in "ABDE"] + [{"letra": "C", "texto": "", "imagen": IMG, "correcta": True}]}
prs, rep = render([imgs])
assert_clean(rep)
slides = list(prs.slides)
disc = [s for s in slides if any(x.name.startswith("Why not") for x in s.shapes) and not any(x.name.startswith("Quiz explanation") for x in s.shapes)]
txt = " ".join(x.text_frame.text for s in disc for x in s.shapes if x.has_text_frame)
assert "Opción A (imagen)" in txt and "Opción E (imagen)" in txt, "image options show their letter and a label"
assert not any(x.name.startswith("!!Quiz source image") for s in disc for x in s.shapes), "no image on the Descartes slides"

for bad, msg in (
    ({**short, "alternativas": [short["alternativas"][0], short["alternativas"][1], {k: v for k, v in short["alternativas"][2].items() if k != "motivo"}]}, "toda opción incorrecta"),
    ({**short, "alternativas": [{**short["alternativas"][0], "motivo": "No"}, *short["alternativas"][1:]]}, "no lleva 'motivo'"),
):
    expect_error([bad], msg)
print("quiz motivo OK")
assert_clean(rep)
