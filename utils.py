import os
import re

def limpar_nome(nome):

    nome = re.sub(r'[\\/:*?"<>|]', "-", nome)

    nome = nome.strip()

    return nome


def criar_pasta(nome):

    os.makedirs(nome, exist_ok=True)