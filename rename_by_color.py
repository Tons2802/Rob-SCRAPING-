"""
Script: rename_by_color.py
Objetivo: Para cada pasta de produto (ex: "COPO SHAKE 500 ML LEITOSO COD 0015"),
abre cada imagem com nome aleatório, detecta a cor dominante do PRODUTO
(ignorando fundo branco/transparente) via k-means, compara com a tabela de
cores do catálogo 9G Plastic, e renomeia a imagem para o nome da cor.

Uso:
    python rename_by_color.py "D:\\PROJETOS\\AXIOM_Catalog_Extractor\\imagens"

Requer: opencv-python, numpy
"""

import os
import sys
import cv2
import numpy as np

# ---------------------------------------------------------------------------
# 1) TABELA DE REFERÊNCIA DE CORES (extraída do catálogo 9G Plastic)
# Ajuste os valores RGB se, ao testar, perceber que alguma cor não bate bem
# com as fotos reais (a foto pode ter iluminação/saturação diferente do print
# do catálogo).
# ---------------------------------------------------------------------------
COLOR_REFERENCE = {
    "VERMELHO":       (200,  30,  30),
    "LARANJA":        (235, 110,  20),
    "AMARELO":        (230, 210,  30),
    "VERDE_BANDEIRA": (20,  110,  50),
    "VERDE_LIMAO":    (90,  190,  50),
    "VERDE":          (40,  160,  70),
    "ROXO":           (100,  40, 140),
    "LILAS":          (150, 120, 200),
    "PINK":           (220,  20, 140),
    "ROSA_BEBE":      (230, 180, 200),
    "ROSA":           (230, 100, 160),
    "AZUL":           (30,   60, 170),
    "AZUL_BEBE":      (110, 190, 230),
    "AZUL_BIC":       (30,   80, 190),
    "TIFANNY":        (30,  190, 190),
    "FUME":           (110, 110, 110),
    "TRANSPARENTE":   (235, 235, 235),
    "CRISTAL":        (235, 235, 235),
    "DOURADO":        (200, 160,  40),
    "BRANCO":         (245, 245, 245),
    "PRATA":          (180, 180, 180),
    "PRETO":          (20,   20,  20),
    "MARROM":         (110,  60,  30),
    "BRONZE":         (150, 110,  60),
    "PEROLA":         (225, 215, 210),
    "MARMORE":        (210, 205, 200),
    "CREME":          (230, 215, 190),
    "CARAMELO":       (200, 150, 100),
    "OBSIDIAN":       (25,   25,  30),
    "BLUE_ICE":       (150, 200, 215),
    "CAPPUCCINO":     (190, 160, 130),
}

# Cores de fundo a ignorar ao calcular a cor dominante (estúdio/branco/transparente)
BACKGROUND_RGB = np.array([255, 255, 255])
BACKGROUND_THRESHOLD = 18  # quanto maior, mais tolerante a variações de branco


def closest_color_name(rgb):
    """Retorna o nome da cor de referência mais próxima (distância euclidiana)."""
    best_name, best_dist = None, float("inf")
    for name, ref_rgb in COLOR_REFERENCE.items():
        dist = np.linalg.norm(np.array(rgb) - np.array(ref_rgb))
        if dist < best_dist:
            best_dist, best_name = dist, name
    return best_name


def dominant_color(image_path, k=3):
    """
    Abre a imagem, remove pixels de fundo (branco/transparente) e retorna
    a cor dominante do produto via k-means.
    """
    img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
    if img is None:
        raise ValueError(f"Não consegui abrir: {image_path}")

    # Se tiver canal alpha (transparência), usa ele pra descartar fundo transparente
    has_alpha = img.shape[2] == 4 if len(img.shape) == 3 else False

    if has_alpha:
        bgr = img[:, :, :3]
        alpha = img[:, :, 3]
        mask_opaque = alpha > 10
    else:
        bgr = img
        mask_opaque = np.ones(img.shape[:2], dtype=bool)

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    pixels = rgb.reshape(-1, 3).astype(np.float32)
    mask_flat = mask_opaque.reshape(-1)

    pixels = pixels[mask_flat]

    # Descarta pixels próximos do branco/fundo de estúdio
    dist_to_bg = np.linalg.norm(pixels - BACKGROUND_RGB, axis=1)
    pixels = pixels[dist_to_bg > BACKGROUND_THRESHOLD]

    if len(pixels) < 10:
        # Sobrou pouca coisa (imagem quase toda branca/transparente) -> assume fundo
        return tuple(BACKGROUND_RGB)

    # k-means pra achar os clusters de cor dominantes
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5)
    k_eff = min(k, len(pixels))
    _, labels, centers = cv2.kmeans(
        pixels, k_eff, None, criteria, 10, cv2.KMEANS_PP_CENTERS
    )

    # Pega o cluster com mais pixels (cor mais presente no produto)
    counts = np.bincount(labels.flatten())
    dominant = centers[np.argmax(counts)]
    return tuple(dominant.astype(int))


def process_folder(folder_path):
    """Processa uma pasta: renomeia cada imagem pra sua cor detectada."""
    valid_ext = (".png", ".jpg", ".jpeg", ".webp")
    files = [f for f in os.listdir(folder_path) if f.lower().endswith(valid_ext)]

    if not files:
        print(f"  (sem imagens em {folder_path})")
        return

    used_names = {}
    print(f"\n📁 {os.path.basename(folder_path)}  ({len(files)} imagens)")

    for fname in files:
        fpath = os.path.join(folder_path, fname)
        try:
            rgb = dominant_color(fpath)
            color_name = closest_color_name(rgb)
        except Exception as e:
            print(f"  ⚠️  Erro em {fname}: {e}")
            continue

        # Evita sobrescrever se detectar a mesma cor duas vezes na mesma pasta
        count = used_names.get(color_name, 0) + 1
        used_names[color_name] = count
        suffix = "" if count == 1 else f"_{count}"

        ext = os.path.splitext(fname)[1]
        new_name = f"{color_name}{suffix}{ext}"
        new_path = os.path.join(folder_path, new_name)

        os.rename(fpath, new_path)
        print(f"  {fname}  ->  {new_name}   (RGB detectado: {rgb})")


def main():
    if len(sys.argv) < 2:
        print("Uso: python rename_by_color.py <pasta_raiz_com_subpastas>")
        sys.exit(1)

    root = sys.argv[1]
    if not os.path.isdir(root):
        print(f"Pasta não encontrada: {root}")
        sys.exit(1)

    subfolders = [
        os.path.join(root, d) for d in os.listdir(root)
        if os.path.isdir(os.path.join(root, d))
    ]

    print(f"Encontradas {len(subfolders)} pastas de produto em {root}")

    for folder in subfolders:
        process_folder(folder)

    print("\n✅ Concluído.")


if __name__ == "__main__":
    main()