import fitz  # pymupdf
import pytesseract
from PIL import Image
import os
import re
import io

# ── Configuração do Tesseract ────────────────────────────────────────────────
# Ajuste o caminho conforme sua instalação do Tesseract OCR.
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# ── Configurações gerais ─────────────────────────────────────────────────────
# Substitua pelo nome do PDF do catálogo que você vai processar.
PDF_PATH = os.getenv("CATALOG_PDF_PATH", "CATALOGO_DO_CLIENTE.pdf")
OUTPUT_DIR = "imagens_organizadas"
DPI = 300

# ── Mapa de produtos por página ──────────────────────────────────────────────
# Substitua com o mapeamento real do catálogo do seu cliente.
# Formato: { numero_pagina: "NOME_DA_PASTA_DE_SAIDA" }
PRODUTOS_PAGINAS = {
    1: "PRODUTO_PAGINA_1",
    2: "PRODUTO_PAGINA_2",
    # Adicione as demais páginas aqui...
}


def limpar_nome(texto):
    """Remove caracteres inválidos para nome de arquivo."""
    texto = texto.replace('\n', ' ').replace('\r', '').strip().upper()
    texto = re.sub(r'[\\/*?:"<>|]', '', texto)
    texto = re.sub(r'\s+', '_', texto)
    return texto


def extrair_imagens_e_cores(page, dpi=300):
    """Extrai imagens e associa com cores via OCR."""
    imagens = page.get_images(full=True)
    blocos_texto = page.get_text("blocks")
    resultados = []

    for img_index, img in enumerate(imagens):
        xref = img[0]
        base_image = page.parent.extract_image(xref)
        img_bytes = base_image["image"]
        img_pil = Image.open(io.BytesIO(img_bytes))

        rects = page.get_image_rects(xref)
        if not rects:
            continue

        for rect in rects:
            area_abaixo = fitz.Rect(rect.x0, rect.y1, rect.x1, rect.y1 + 40)
            texto_cor = ""

            for bloco in blocos_texto:
                bx0, by0, bx1, by1, texto, *_ = bloco
                bloco_rect = fitz.Rect(bx0, by0, bx1, by1)
                if bloco_rect.intersects(area_abaixo):
                    texto_cor = texto.strip()
                    break

            if texto_cor:
                resultados.append((img_pil, texto_cor))

    return resultados


def processar_pdf():
    doc = fitz.open(PDF_PATH)
    total_paginas = len(doc)
    print(f"📄 PDF aberto: {total_paginas} páginas encontradas\n")

    for num_pagina in range(total_paginas):
        page = doc[num_pagina]
        pagina_num = num_pagina + 1

        produto = PRODUTOS_PAGINAS.get(pagina_num)
        if not produto:
            texto_pagina = page.get_text()
            print(f"⚠️  Página {pagina_num} sem mapeamento — texto detectado:\n{texto_pagina[:200]}\n")
            continue

        print(f"📦 Processando página {pagina_num}: {produto}")

        pasta_produto = os.path.join(OUTPUT_DIR, produto)
        os.makedirs(pasta_produto, exist_ok=True)

        resultados = extrair_imagens_e_cores(page, dpi=DPI)

        if not resultados:
            print(f"   ⚠️  Nenhuma imagem encontrada nessa página")
            continue

        for img, cor in resultados:
            cor_limpa = limpar_nome(cor)

            if len(cor_limpa) < 2 or len(cor_limpa) > 40:
                print(f"   ⚠️  Ignorado (nome inválido): {repr(cor)}")
                continue

            nome_arquivo = cor_limpa + ".png"
            caminho_saida = os.path.join(pasta_produto, nome_arquivo)
            img.save(caminho_saida, "PNG", dpi=(DPI, DPI))
            print(f"   ✅ Salvo: {nome_arquivo}")

    doc.close()
    print("\n🎉 Extração concluída!")


if __name__ == "__main__":
    processar_pdf()
