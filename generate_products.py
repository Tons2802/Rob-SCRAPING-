"""
Script: generate_products.py
Objetivo: varre a pasta "imagens_organizadas" (gerada pelo download_by_product.py)
e monta o array PRODUCTS pronto para colar no app.js do site, no formato:

const PRODUCTS = [
  { id: 1, name: "...", cat: "copos", desc: "...", caixa: "Caixa c/ 200 un.",
    cores: [ {nome:"Vermelho", img:"images/produtos/copo_shake_500ml_leitoso/vermelho.png"}, ... ] },
  ...
];

Uso:
    python generate_products.py
Gera o arquivo: products.js (na mesma pasta onde você rodar o script)

⚠️  Os metadados de produto (PRODUCT_META) foram removidos pois contêm
    informações específicas do cliente. Preencha com os dados do seu projeto.
"""

import os
import json
import shutil

INPUT_ROOT = "imagens_organizadas"
OUTPUT_JS = "products.js"
OUTPUT_IMG_ROOT = "images_site/produtos"
IMG_BASE_URL = "images/produtos"

# ── Metadados por pasta ───────────────────────────────────────────────────────
# Formato: "NOME_DA_PASTA": ("Nome Bonito", "categoria", "Descrição.", "Qtd. por caixa")
# Substitua com os metadados reais dos produtos do seu cliente.
PRODUCT_META = {
    # "NOME_PASTA_EXEMPLO": ("Nome do Produto", "categoria", "Descrição.", "Caixa c/ X un."),
}

# Mapeamento de nomes de cor (nome do arquivo -> nome de exibição)
COLOR_DISPLAY = {
    "VERMELHO": "Vermelho", "AMARELO": "Amarelo",
    "LARANJA": "Laranja", "ROXO": "Roxo",
    "PINK": "Pink", "LILAS": "Lilás",
    "ROSA_BEBE": "Rosa Bebê", "ROSA": "Rosa",
    "AZUL": "Azul", "AZUL_BEBE": "Azul Bebê", "AZUL_BIC": "Azul Bic",
    "TIFANNY": "Tifanny", "VERDE": "Verde",
    "VERDE_BANDEIRA": "Verde Bandeira", "VERDE_LIMAO": "Verde Limão",
    "FUME": "Fumê", "TRANSPARENTE": "Transparente", "CRISTAL": "Cristal",
    "DOURADO": "Dourado", "BRANCO": "Branco", "PRATA": "Prata",
    "PRETO": "Preto", "MARROM": "Marrom",
}


def display_color(raw_stem):
    if raw_stem in COLOR_DISPLAY:
        return COLOR_DISPLAY[raw_stem]
    return raw_stem.replace("_", " ").title()


def main():
    if not os.path.isdir(INPUT_ROOT):
        print(f"Pasta não encontrada: {INPUT_ROOT}")
        return

    products = []
    next_id = 1

    for folder in sorted(os.listdir(INPUT_ROOT)):
        folder_path = os.path.join(INPUT_ROOT, folder)
        if not os.path.isdir(folder_path):
            continue

        meta = PRODUCT_META.get(folder)
        if meta:
            name, cat, desc, caixa = meta
        else:
            name = folder.replace("_", " ").title()
            cat = "outros"
            desc = "Descrição a confirmar."
            caixa = "Consulte quantidade."
            print(f"⚠️  Pasta sem metadado cadastrado: {folder} (usando fallback)")

        valid_ext = (".png", ".jpg", ".jpeg", ".webp")
        files_list = sorted(f for f in os.listdir(folder_path) if f.lower().endswith(valid_ext))

        folder_lower = folder.lower()
        dest_folder = os.path.join(OUTPUT_IMG_ROOT, folder_lower)
        os.makedirs(dest_folder, exist_ok=True)

        cores = []
        for fname in files_list:
            stem = os.path.splitext(fname)[0]
            color_name = display_color(stem)
            fname_lower = fname.lower()

            shutil.copy2(
                os.path.join(folder_path, fname),
                os.path.join(dest_folder, fname_lower),
            )

            img_path = f"{IMG_BASE_URL}/{folder_lower}/{fname_lower}"
            cores.append({"nome": color_name, "img": img_path})

        if not cores:
            print(f"⚠️  Pasta sem imagens: {folder}")
            continue

        products.append({
            "id": next_id,
            "name": name,
            "cat": cat,
            "desc": desc,
            "caixa": caixa,
            "cores": cores,
        })
        next_id += 1

    js_content = "const PRODUCTS = " + json.dumps(products, ensure_ascii=False, indent=2) + ";\n"

    with open(OUTPUT_JS, "w", encoding="utf-8") as f:
        f.write(js_content)

    print(f"\n✅ Gerados {len(products)} produtos em '{OUTPUT_JS}'")
    print(f"✅ Imagens copiadas para '{OUTPUT_IMG_ROOT}'")


if __name__ == "__main__":
    main()
