import fitz

PDF = "CATALAGO OFICIAL 2026.pdf"

doc = fitz.open(PDF)

for numero, pagina in enumerate(doc, start=1):

    print("\n" + "=" * 80)
    print(f"PÁGINA {numero}")
    print("=" * 80)

    texto = pagina.get_text()

    print(texto)