from pypdf import PdfReader

archivo = "PRECAI_2026.pdf"

reader = PdfReader(archivo)

texto = ""

for pagina in reader.pages:
    contenido = pagina.extract_text()

    if contenido:
        texto += contenido

print()
print(texto[:3000])
print()