import fitz
import os

PDF = "CATALAGO OFICIAL 2026.pdf"

PASTA = "paginas"

os.makedirs(PASTA, exist_ok=True)

doc = fitz.open(PDF)

print("=" * 60)
print("CONVERTENDO PDF EM IMAGENS")
print("=" * 60)

for numero, pagina in enumerate(doc, start=1):

    matriz = fitz.Matrix(3, 3)

    pix = pagina.get_pixmap(matrix=matriz)

    nome = os.path.join(PASTA, f"pagina_{numero:03}.png")

    pix.save(nome)

    print(f"Página {numero} salva.")

print()
print("=" * 60)
print("FINALIZADO")
print("=" * 60)