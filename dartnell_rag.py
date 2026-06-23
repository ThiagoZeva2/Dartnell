from ollama import chat
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import os
import numpy as np

# ==========================
# CONFIGURACION
# ==========================

DEBUG = False

# ==========================
# MODELO EMBEDDINGS
# ==========================

embedder = SentenceTransformer('all-MiniLM-L6-v2')

# ==========================
# CARGAR DOCUMENTOS
# ==========================

chunks = []

carpeta = "docs"

contador = 0

for root, dirs, files in os.walk(carpeta):

    for archivo in files:

        if archivo.endswith(".pdf"):

            ruta = os.path.join(root, archivo)

            contador += 1

            if DEBUG:
                print(f"Indexando: {ruta}")

            reader = PdfReader(ruta)

            texto = ""

            for pagina in reader.pages:

                contenido = pagina.extract_text()

                if contenido:
                    texto += contenido + "\n"

            # ==========================
            # EXTRAER TITULO OFICIAL LIMPIO
            # ==========================

            lineas = texto.splitlines()

            titulo_documento = archivo

            for i, linea in enumerate(lineas):

                linea_lower = linea.lower()

                if "ordenanza fap" in linea_lower:

                    bloque = []

                    for j in range(i, min(i + 4, len(lineas))):

                        l = lineas[j].strip()

                        if len(l) > 3:

                            bloque.append(l)

                    titulo_documento = " ".join(bloque)

                    break

            # ==========================
            # CHUNKING
            # ==========================

            tamaño = 800

            for i in range(0, len(texto), tamaño):

                chunk = texto[i:i+tamaño]

                chunks.append({

                    "texto": f"""
DOCUMENTO OFICIAL:

{titulo_documento}

CATEGORIA:

{os.path.basename(root)}

{chunk}
""",

                    "archivo": archivo,

                    "titulo": titulo_documento,

                    "categoria": os.path.basename(root)

                })

print()
print(f"Base documental cargada: {contador} PDFs.")
print()

# ==========================
# CREAR EMBEDDINGS
# ==========================

chunk_embeddings = embedder.encode(

    [c["texto"] for c in chunks]

)

# ==========================
# PREGUNTA
# ==========================

pregunta = input("Pregunta: ")

# ==========================
# EMBEDDING PREGUNTA
# ==========================

pregunta_embedding = embedder.encode([pregunta])

# ==========================
# BUSQUEDA SEMANTICA
# ==========================

scores = cosine_similarity(

    pregunta_embedding,
    chunk_embeddings

)[0]

top_indices = np.argsort(scores)[-10:][::-1]

# ==========================
# DEDUP DOCUMENTOS
# ==========================

documentos_usados = set()

documentos_encontrados = []

contexto = ""

for idx in top_indices:

    chunk = chunks[idx]

    if chunk["archivo"] in documentos_usados:
        continue

    documentos_usados.add(chunk["archivo"])

    documentos_encontrados.append(
        chunk["titulo"]
    )

    contexto += f"""
DOCUMENTO OFICIAL:
{chunk['titulo']}

CATEGORIA:
{chunk['categoria']}

{chunk['texto']}

------------------------
"""

# ==========================
# DETECTOR CONSULTAS DOCUMENTALES
# ==========================

consulta_documental = any(

    x in pregunta.lower()

    for x in [

        "qué ordenanzas",
        "que ordenanzas",
        "qué documentos",
        "que documentos",
        "qué normas",
        "que normas",
        "qué directivas",
        "que directivas"

    ]

)

# ==========================
# MODO DOCUMENTAL
# ==========================

if consulta_documental:

    print()
    print("===== DARTNELL =====\n")

    if documentos_encontrados:

        print("Documentos relacionados encontrados:\n")

        for doc in documentos_encontrados:

            print("-", doc)

    else:

        print("No se encontraron documentos relacionados.")

    print()

# ==========================
# MODO QA NORMAL
# ==========================

else:

    respuesta = chat(

        model='gemma4:e2b',

        messages=[

            {
                'role':'system',

                'content':'''
Tu nombre es Dartnell.

Eres un asistente especializado en normativa
y documentación institucional de la Fuerza Aérea del Perú.

Reglas:

1. Si te preguntan quién eres,
preséntate normalmente.

2. Si te indican su nombre o grado,
menciónalo cordialmente.

3. Si te preguntan por tu nombre, responde:

"Mi nombre deriva del aviador e ingeniero Jorge Chavez Dartnell,
considerado el máximo héroe de la aviación civil peruana."

4. Usa prioritariamente el contexto documental.

5. Cuando cites información,
indica el documento oficial si aparece disponible.

6. Si la información no aparece claramente,
indícalo explícitamente.

7. Si la consulta NO pertenece a:
- FAP
- normativas
- reglamentos
- directivas
- documentación institucional

responde EXACTAMENTE:

"Soy Dartnell. Solo proporciono asistencia sobre documentación y normativa institucional FAP."
'''
            },

            {
                'role':'user',

                'content':f'''
CONTEXTO:

{contexto}

PREGUNTA:

{pregunta}
'''
            }

        ]

    )

    print()
    print("===== DARTNELL =====\n")
    print(respuesta['message']['content'])
    print()