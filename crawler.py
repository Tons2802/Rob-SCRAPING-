from bs4 import BeautifulSoup

# ── Configuração ─────────────────────────────────────────────────────────────
# Este script espera um arquivo HTML salvo localmente do site alvo.
# Substitua "pagina.html" pelo arquivo HTML que você salvou manualmente.
# NÃO suba o arquivo HTML do cliente junto com este script.
HTML_FILE = "pagina.html"  # <-- arquivo local, NÃO incluir no repositório público

with open(HTML_FILE, "r", encoding="utf-8") as arquivo:
    html = arquivo.read()

soup = BeautifulSoup(html, "html.parser")

print("=" * 60)
print("LINKS DOS PRODUTOS")
print("=" * 60)

links_encontrados = set()

for link in soup.find_all("a", href=True):
    href = link["href"]
    if "produtos.php?p=" in href:
        links_encontrados.add(href)

for i, link in enumerate(sorted(links_encontrados), start=1):
    print(f"{i:02d} - {link}")

with open("links_produtos.txt", "w", encoding="utf-8") as arquivo:
    for i, link in enumerate(sorted(links_encontrados), start=1):
        arquivo.write(link + "\n")

print(f"Foram encontrados {len(links_encontrados)} produtos.")
print("Arquivo links_produtos.txt criado com sucesso!")
