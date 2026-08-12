import os

def baixar_imagem(sessao, url, pasta):

    os.makedirs(pasta, exist_ok=True)

    nome = url.split("/")[-1]

    caminho = os.path.join(pasta, nome)

    if os.path.exists(caminho):
        return

    resposta = sessao.get(url, timeout=30)

    with open(caminho, "wb") as arquivo:
        arquivo.write(resposta.content)

    print("      ✔", nome)