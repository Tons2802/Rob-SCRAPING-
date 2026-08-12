"""
Script: download_by_product.py
Objetivo: Visita cada página de produto do site alvo, extrai o par
(URL da imagem, nome da cor) que já vem pronto na página, e baixa cada
imagem numa pasta com o nome do produto, já nomeada com a cor certa.

Isso elimina a necessidade de "adivinhar" a cor depois (k-means) porque
o nome já vem direto da fonte confiável (o próprio site).

Requer: requests, beautifulsoup4
    pip install requests beautifulsoup4

Uso:
    python download_by_product.py

⚠️  Defina BASE_URL no arquivo .env ou substitua pelo endereço do site alvo.
"""

import os
import re
import time
import unicodedata
import requests
from bs4 import BeautifulSoup

# ── Configuração ─────────────────────────────────────────────────────────────
# Substitua pelo domínio do site alvo ou carregue de uma variável de ambiente.
BASE_URL = os.getenv("TARGET_BASE_URL", "https://YOUR_CLIENT_SITE_URL/")
OUTPUT_ROOT = "imagens_organizadas"  # pasta raiz onde tudo será salvo

# ── Lista de produtos: (nome_do_produto, path_da_pagina) ────────────────────
# Extraída do menu "Produtos" do site.
# Substitua pelos produtos reais do site que você vai fazer scraping.
PRODUCTS = [
    ("PRODUTO EXEMPLO 1", "produtos.php?p=HASH_PRODUTO_1"),
    ("PRODUTO EXEMPLO 2", "produtos.php?p=HASH_PRODUTO_2"),
    # Adicione os demais produtos aqui...
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}


def sanitize(name):
    """Remove acentos e caracteres inválidos pra usar como nome de pasta/arquivo."""
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    name = re.sub(r"[^\w\s-]", "", name).strip()
    name = re.sub(r"[-\s]+", "_", name)
    return name


def extract_image_color_pairs(html):
    """
    Extrai pares (url_imagem, nome_cor) da página de produto.
    Padrão: <img src="..."> seguido de um heading (h1-h6) com o nome da cor.
    """
    soup = BeautifulSoup(html, "html.parser")
    pairs = []

    imgs = soup.find_all("img", src=re.compile(r"/login/arquivos/"))

    for img in imgs:
        src = img.get("src")
        color_name = None

        heading = img.find_next(["h1", "h2", "h3", "h4", "h5", "h6"])
        if heading and heading.get_text(strip=True):
            text = heading.get_text(strip=True)
            if len(text) <= 40:
                color_name = text

        if not color_name:
            node = img.find_next(string=True)
            for _ in range(5):
                if node and node.strip() and len(node.strip()) <= 40:
                    color_name = node.strip()
                    break
                node = node.find_next(string=True) if node else None

        if color_name:
            pairs.append((src, color_name))

    return pairs


def download_image(url, dest_path):
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    with open(dest_path, "wb") as f:
        f.write(resp.content)


def main():
    os.makedirs(OUTPUT_ROOT, exist_ok=True)

    for product_name, path in PRODUCTS:
        full_url = BASE_URL + path
        folder_name = sanitize(product_name)
        folder_path = os.path.join(OUTPUT_ROOT, folder_name)
        os.makedirs(folder_path, exist_ok=True)

        print(f"\n📦 {product_name}")
        try:
            resp = requests.get(full_url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
        except Exception as e:
            print(f"  ⚠️  Erro ao acessar página: {e}")
            continue

        pairs = extract_image_color_pairs(resp.text)
        if not pairs:
            print("  ⚠️  Nenhuma imagem/cor encontrada")
            continue

        used = {}
        for img_src, color_name in pairs:
            img_url = img_src if img_src.startswith("http") else BASE_URL.rstrip("/") + img_src
            color_clean = sanitize(color_name)
            count = used.get(color_clean, 0) + 1
            used[color_clean] = count
            suffix = "" if count == 1 else f"_{count}"
            ext = os.path.splitext(img_url)[1] or ".png"
            dest = os.path.join(folder_path, f"{color_clean}{suffix}{ext}")

            try:
                download_image(img_url, dest)
                print(f"  ✅ {color_name} -> {os.path.basename(dest)}")
            except Exception as e:
                print(f"  ⚠️  Erro baixando {color_name}: {e}")

            time.sleep(0.3)

    print("\n✅ Concluído. Imagens organizadas em:", os.path.abspath(OUTPUT_ROOT))


if __name__ == "__main__":
    main()
