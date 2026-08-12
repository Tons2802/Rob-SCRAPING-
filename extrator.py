import random
import time
import requests
from bs4 import BeautifulSoup

from session_manager import criar_sessao
from downloader import baixar_imagem
from utils import limpar_nome

# ── Configuração ─────────────────────────────────────────────────────────────
# Substitua pelo domínio do site alvo ou carregue de uma variável de ambiente.
import os
BASE_URL = os.getenv("TARGET_BASE_URL", "https://YOUR_CLIENT_SITE_URL")


def iniciar_extracao():

    print("=" * 60)
    print(" Catalog Extractor v2.0")
    print("=" * 60)
    print()

    sessao = criar_sessao()

    with open("links_produtos.txt", "r", encoding="utf-8") as arquivo:
        links = [
            linha.strip()
            for linha in arquivo
            if linha.strip()
        ]

    total_produtos = len(links)
    total_imagens = 0

    for indice, url in enumerate(links, start=1):

        print("-" * 60)
        print(f"[{indice}/{total_produtos}]")

        try:
            resposta = sessao.get(url, timeout=30)
            resposta.raise_for_status()

            soup = BeautifulSoup(resposta.text, "html.parser")

            titulo = soup.find("h2")

            if titulo:
                nome_produto = limpar_nome(titulo.get_text(strip=True))
            else:
                nome_produto = f"Produto_{indice}"

            print(nome_produto)

            imagens_produto = 0

            for img in soup.find_all("img"):
                src = img.get("src")

                if not src:
                    continue

                if src.startswith("/"):
                    src = BASE_URL + src

                if "/login/arquivos/" not in src:
                    continue

                baixar_imagem(
                    sessao=sessao,
                    url=src,
                    pasta=f"imagens/{nome_produto}"
                )

                imagens_produto += 1
                total_imagens += 1

            print(f"Imagens: {imagens_produto}")

            time.sleep(random.uniform(0.8, 1.8))

        except requests.RequestException as erro:
            print("ERRO:")
            print(erro)
            continue

    print()
    print("=" * 60)
    print("EXTRAÇÃO FINALIZADA")
    print("=" * 60)

    print(f"Produtos : {total_produtos}")
    print(f"Imagens  : {total_imagens}")
