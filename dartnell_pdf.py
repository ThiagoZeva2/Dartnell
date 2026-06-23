from ollama import chat
from pypdf import PdfReader

# =========================
# 1. CARGAR PDF
# =========================

archivo = "PRECAI_2026.pdf"
DEBUG = False
reader = PdfReader(archivo)

texto = ""

for pagina in reader.pages:

    contenido = pagina.extract_text()

    if contenido:
        texto += contenido + "\n"

# =========================
# 2. PREGUNTA
# =========================

pregunta = "¿Qué áreas del PRECAI existen?"

# =========================
# 3. RETRIEVAL SIMPLE
# =========================

lineas = texto.splitlines()

bloques = []

keywords = ["áreas", "area", "preca"]

for i, linea in enumerate(lineas):

    linea_lower = linea.lower()

    if any(k in linea_lower for k in keywords):

        inicio = max(0, i - 5)
        fin = min(len(lineas), i + 15)

        bloque = "\n".join(lineas[inicio:fin])

        bloques.append(bloque)

# =========================
# 4. LIMPIEZA (CLAVE)
# =========================

# quitar duplicados manteniendo orden
bloques_unicos = list(dict.fromkeys(bloques))

# limitar contexto (EVITA RUIDO)
def score(bloque):
    return sum(bloque.lower().count(k) for k in ["áreas", "area", "preca"])

bloques_ordenados = sorted(bloques_unicos, key=score, reverse=True)

contexto = "\n\n---\n\n".join(bloques_ordenados[:2])

# =========================
# 5. DEBUG (ver qué está entrando)
# =========================

if DEBUG:
    print("\n===== CONTEXTO ENCONTRADO =====\n")
    print(contexto)
    print("\nTOTAL BLOQUES:", len(bloques_unicos))
    print("\n===============================\n")

# =========================
# 6. CONSULTA AL MODELO
# =========================

respuesta = chat(

    model='gemma4:e2b',

    messages=[

        {
            'role': 'system',
            'content': '''
Responde SOLO usando el contexto proporcionado.

Si la información no está en el contexto,
indícalo claramente.
'''
        },

        {
            'role': 'user',
            'content': f'''
CONTEXTO:

{contexto}

PREGUNTA:

{pregunta}
'''
        }

    ]

)

# =========================
# 7. OUTPUT
# =========================

print()
print("===== RESPUESTA DARTNELL =====\n")
print(respuesta['message']['content'])
print()