import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from harness import BOTTOM, assert_clean, box, expect_error, render, slide_of  # noqa: E402

# Real slides that used to fail R14: repeated pairs, fan-out to far nodes, crossing spans and a star.
SLIDES = [
 {
  "tipo": "flujo_eventos",
  "titular": "Cada llamada por red suma [[latencia]] a la operación completa",
  "disposicion": "fila",
  "nodos": [
   {
    "id": "pe",
    "titulo": "Pedidos",
    "icono": "shopping_cart"
   },
   {
    "id": "pa",
    "titulo": "Pagos",
    "icono": "payments"
   },
   {
    "id": "co",
    "titulo": "Cocina",
    "icono": "restaurant"
   },
   {
    "id": "re",
    "titulo": "Reparto",
    "icono": "local_shipping"
   }
  ],
  "eventos": [
   {
    "desde": "pe",
    "hasta": "pa",
    "evento": "llamar",
    "detalle": "cruza la red y espera"
   },
   {
    "desde": "pe",
    "hasta": "co",
    "evento": "llamar",
    "detalle": "otra espera más"
   },
   {
    "desde": "pe",
    "hasta": "re",
    "evento": "llamar",
    "detalle": "y una más"
   }
  ]
 },
 {
  "tipo": "flujo_eventos",
  "disposicion": "fila",
  "titular": "La entrega es [[al menos una vez]], así que un evento puede repetirse",
  "nodos": [
   {
    "id": "pag",
    "titulo": "Pagos",
    "icono": "payments"
   },
   {
    "id": "int",
    "titulo": "Intermediario",
    "icono": "hub"
   },
   {
    "id": "coc",
    "titulo": "Cocina",
    "icono": "restaurant"
   }
  ],
  "eventos": [
   {
    "desde": "pag",
    "hasta": "int",
    "evento": "pago.aprobado",
    "detalle": "se publica"
   },
   {
    "desde": "int",
    "hasta": "coc",
    "evento": "pago.aprobado",
    "detalle": "primera entrega"
   },
   {
    "desde": "int",
    "hasta": "coc",
    "evento": "pago.aprobado",
    "detalle": "se repite sin confirmación"
   }
  ]
 },
 {
  "tipo": "flujo_eventos",
  "titular": "[[Workflows]] guarda la respuesta de cada paso y la reutiliza después",
  "nodos": [
   {
    "id": "wf",
    "titulo": "Workflows",
    "icono": "account_tree"
   },
   {
    "id": "mem",
    "titulo": "Variables",
    "detalle": "Estado",
    "icono": "database"
   },
   {
    "id": "pag",
    "titulo": "Pagos",
    "icono": "payments"
   },
   {
    "id": "coc",
    "titulo": "Cocina",
    "icono": "restaurant"
   }
  ],
  "eventos": [
   {
    "desde": "wf",
    "hasta": "pag",
    "evento": "cobrar",
    "detalle": "Pide el cobro"
   },
   {
    "desde": "pag",
    "hasta": "mem",
    "evento": "pago.ok",
    "detalle": "Queda guardado"
   },
   {
    "desde": "wf",
    "hasta": "coc",
    "evento": "cocinar",
    "detalle": "Pide preparar"
   },
   {
    "desde": "mem",
    "hasta": "coc",
    "evento": "pago.id",
    "detalle": "Cocina lo reutiliza"
   }
  ]
 },
 {
  "tipo": "flujo_eventos",
  "titular": "Si el proceso se corta tras bloquear stock, en coreografía [[nadie]] lo nota",
  "nodos": [
   {
    "id": "ped",
    "titulo": "Pedidos",
    "icono": "receipt_long"
   },
   {
    "id": "stk",
    "titulo": "Stock",
    "icono": "storage"
   },
   {
    "id": "avi",
    "titulo": "Avisos",
    "icono": "notifications"
   }
  ],
  "eventos": [
   {
    "desde": "ped",
    "hasta": "stk",
    "evento": "stock.bloquear",
    "detalle": "Reserva los insumos"
   },
   {
    "desde": "stk",
    "hasta": "ped",
    "evento": "stock.bloqueado",
    "detalle": "Insumos reservados"
   },
   {
    "desde": "ped",
    "hasta": "stk",
    "evento": "stock.actualizar",
    "detalle": "Falla y nunca sale"
   }
  ]
 },
 {
  "tipo": "flujo_eventos",
  "titular": "Lo mejor suele ser [[combinar]] Workflows dentro y Eventarc entre dominios",
  "nodos": [
   {
    "id": "eva",
    "titulo": "Eventarc",
    "icono": "hub"
   },
   {
    "id": "gcs",
    "titulo": "Cloud Storage",
    "icono": "storage"
   },
   {
    "id": "ped",
    "titulo": "Pedidos",
    "icono": "account_tree",
    "detalle": "workflow"
   },
   {
    "id": "rep",
    "titulo": "Reparto",
    "icono": "local_shipping",
    "detalle": "workflow"
   },
   {
    "id": "avi",
    "titulo": "Avisos",
    "icono": "notifications",
    "detalle": "workflow"
   }
  ],
  "eventos": [
   {
    "desde": "gcs",
    "hasta": "eva",
    "evento": "archivo.nuevo",
    "detalle": "Llega un pedido"
   },
   {
    "desde": "eva",
    "hasta": "ped",
    "evento": "inicia",
    "detalle": "Lo ejecuta"
   },
   {
    "desde": "ped",
    "hasta": "eva",
    "evento": "pedido.listo",
    "detalle": "Lo publica"
   },
   {
    "desde": "eva",
    "hasta": "rep",
    "evento": "inicia",
    "detalle": "Lo ejecuta"
   },
   {
    "desde": "eva",
    "hasta": "avi",
    "evento": "inicia",
    "detalle": "Lo ejecuta"
   }
  ],
  "disposicion": "estrella"
 },
 {
  "tipo": "flujo_eventos",
  "titular": "Un [[500]] hace que la cola reintente y un [[200]] cierra la tarea",
  "disposicion": "fila",
  "nodos": [
   {
    "id": "pedidos",
    "titulo": "Pedidos",
    "detalle": "crea tarea",
    "icono": "restaurant"
   },
   {
    "id": "cola",
    "titulo": "Cola",
    "detalle": "avisos-sms",
    "icono": "low_priority"
   },
   {
    "id": "avisos",
    "titulo": "Avisos",
    "detalle": "Cloud Run",
    "icono": "notifications"
   }
  ],
  "eventos": [
   {
    "desde": "cola",
    "hasta": "avisos",
    "evento": "POST",
    "detalle": "entrega la tarea"
   },
   {
    "desde": "avisos",
    "hasta": "cola",
    "evento": "500",
    "detalle": "falló, reintenta"
   },
   {
    "desde": "cola",
    "hasta": "avisos",
    "evento": "POST",
    "detalle": "segundo intento"
   },
   {
    "desde": "avisos",
    "hasta": "cola",
    "evento": "200",
    "detalle": "listo, se cierra"
   }
  ]
 },
 {
  "tipo": "flujo_eventos",
  "titular": "Subir una foto al bucket [[dispara]] una cadena de servicios sin código de pegamento",
  "disposicion": "fila",
  "nodos": [
   {
    "id": "gcs",
    "titulo": "Storage",
    "icono": "cloud_upload"
   },
   {
    "id": "arc",
    "titulo": "Eventarc",
    "icono": "bolt"
   },
   {
    "id": "wf",
    "titulo": "Workflows",
    "icono": "account_tree"
   },
   {
    "id": "vis",
    "titulo": "Vision API",
    "icono": "visibility"
   },
   {
    "id": "fs",
    "titulo": "Firestore",
    "icono": "database"
   },
   {
    "id": "ct",
    "titulo": "Cloud Tasks",
    "icono": "low_priority"
   }
  ],
  "eventos": [
   {
    "desde": "gcs",
    "hasta": "arc",
    "evento": "objeto.creado",
    "detalle": "llega una foto"
   },
   {
    "desde": "arc",
    "hasta": "wf",
    "evento": "inicia",
    "detalle": "pasa bucket y archivo"
   },
   {
    "desde": "wf",
    "hasta": "vis",
    "evento": "analiza",
    "detalle": "etiquetas y seguridad"
   },
   {
    "desde": "wf",
    "hasta": "fs",
    "evento": "guarda",
    "detalle": "solo si es segura"
   },
   {
    "desde": "wf",
    "hasta": "ct",
    "evento": "encola",
    "detalle": "tarea de miniatura"
   }
  ]
 }
]

prs, rep = render(SLIDES)
assert_clean(rep)
for k, spec in enumerate(SLIDES, 1):
    s = slide_of(prs, k)
    markers = [x for x in s.shapes if x.name.startswith("Flow step ")]
    assert len(markers) == len(spec["eventos"]), spec["titular"]
    for m in markers:
        x0, y0, x1, y1 = box(m)
        assert x0 >= 0 and x1 <= 13.34 and y0 >= 0 and y1 <= BOTTOM, f"{m.name} sale de la lámina o pasa de {BOTTOM} in: {box(m)}"
    flat = [x for x in s.shapes if x.name.startswith("Flow arrow ") and x.begin_y == x.end_y]
    for i, a in enumerate(flat):
        for b in flat[i + 1:]:
            a0, a1 = sorted((a.begin_x, a.end_x))
            b0, b1 = sorted((b.begin_x, b.end_x))
            if a0 < b1 and b0 < a1:
                gap = abs(a.begin_y - b.begin_y) / 914400
                assert gap >= 0.2 - 1e-6, f"{spec['titular']}: {a.name} y {b.name} corren a {gap:.2f} in"

too_many = {"tipo": "flujo_eventos", "titular": "Demasiados saltos largos no caben sobre la fila",
            "nodos": [{"id": c, "titulo": c.upper(), "icono": "hub", "detalle": "x"} for c in "abcdef"],
            "eventos": [{"desde": "a", "hasta": c, "evento": "e", "detalle": "d"} for c in "cdef"] + [{"desde": "b", "hasta": "f", "evento": "e", "detalle": "d"}]}
expect_error([too_many], "quita")
print("lanes OK")
