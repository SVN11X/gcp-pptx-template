"""Render a small learning deck with gcp_layouts and lint it, for the case scripts of this folder."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import gcp_layouts as gl  # noqa: E402
import ux_lint  # noqa: E402

BOTTOM = 6.33
EMU = 914400


def render(slides, terms=None, closing=None):
    spec = {
        "titulo_presentacion": "Prueba de tipos nuevos",
        "pie_marca": "Prueba",
        "modo_uso": "aprendizaje_gcp",
        "transiciones": {"modo": "morph_y_fade", "animaciones_progresivas": True, "revelado": "clic"},
        "capitulos": [{"titulo": "Capítulo de prueba", "resumen": "Tipos nuevos", "icono": "school"}],
        "terminos": terms or [],
        "laminas": [
            {"tipo": "portada", "titulo": "Prueba de tipos nuevos", "subtitulo": "Render y lint", "notas": "Portada."},
            {"tipo": "agenda", "titular": "Un capítulo de prueba", "notas": "Agenda."},
            {"tipo": "portadilla_capitulo", "capitulo": 1, "notas": "Portadilla."},
            *[{**s, "capitulo": 1, "notas": s.get("notas", "Notas de prueba.")} for s in slides],
            {"tipo": "cierre", "capitulo": 1, "titular": "Cierre de la prueba", "conclusion": "Fin.",
             "decisiones": [{"decision": "Revisar", "responsable": "Equipo", "semana": "Hoy"}], "notas": "Cierre.", **(closing or {})},
        ],
    }
    prs = gl.render_deck(spec)
    rep = ux_lint.lint_presentation(prs, "prueba")
    return prs, rep


def slide_of(prs, k):
    """k-th new slide (1-based), after cover, agenda and section break."""
    return list(prs.slides)[2 + k]


def shapes(slide, prefix):
    return [s for s in slide.shapes if s.name.startswith(prefix)]


def box(s):
    return s.left / EMU, s.top / EMU, (s.left + s.width) / EMU, (s.top + s.height) / EMU


def assert_clean(rep):
    assert not rep.errors, "\n".join(map(str, rep.errors))


def assert_inside(slide, prefixes, bottom=BOTTOM):
    for s in slide.shapes:
        if s.name.startswith(prefixes):
            x0, y0, x1, y1 = box(s)
            assert x0 >= 0.6 and x1 <= 12.73 and y0 >= 0.45 and y1 <= bottom + 0.01, f"{s.name} sale del área: {box(s)}"


def overlaps(a, b, pad=0.0):
    ax0, ay0, ax1, ay1 = box(a)
    bx0, by0, bx1, by1 = box(b)
    return ax0 < bx1 - pad and bx0 < ax1 - pad and ay0 < by1 - pad and by0 < ay1 - pad


def clicks(slide):
    appear, problems = ux_lint.timeline(slide)
    assert not problems, problems
    return appear


def expect_error(slides, fragment):
    try:
        render(slides)
    except ValueError as e:
        assert fragment.lower() in str(e).lower(), f"mensaje inesperado: {e}"
        return
    raise AssertionError(f"se esperaba un ValueError con '{fragment}'")
