import fitz
import os

PDF = "CATALAGO OFICIAL 2026.pdf"

PASTA = "imagens_pdf"

os.makedirs(PASTA, exist_ok=True)

doc = fitz.open(PDF)

contador = 1

for numero_pagina in range(len(doc)):

    pagina = doc.load_page(numero_pagina)

    imagens = pagina.get_images(full=True)

    print(f"\nPágina {numero_pagina + 1}: {len(imagens)} imagens encontradas")

    for img in imagens:

        xref = img[0]

        imagem = doc.extract_image(xref)

        dados = imagem["image"]
        extensao = imagem["ext"]

        nome = os.path.join(
            PASTA,
            f"pagina_{numero_pagina+1:03}_{contador}.{extensao}"
        )

        with open(nome, "wb") as arquivo:
            arquivo.write(dados)

        print(f"   -> {os.path.basename(nome)}")

        contador += 1

print("\nExtração finalizada!")