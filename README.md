🤖 Robô Raspador — Catálogo Automático de Produtos
⚠️ Aviso: Informações sensíveis (URLs do cliente, nomes de arquivos do cliente, metadados de produtos) foram removidas por segurança e substituições por variáveis ​​de ambiente e placeholders.

📋 Sobre o Projeto
Robô desenvolvido para automatizar o processo de download, organização e catalogação de imagens de produtos a partir de um site de e-commerce. O sistema é capaz de:

Fazer scraping das páginas do produto e extrair imagens já com o nome da cor correta (direto da fonte)
Baixar e organizar as imagens do produto e cor automaticamente
Extrair imagens de catálogos PDF via OCR
Gerar um arquivo products.jspronto para uso em um site/catálogo digital
🛠️ Tecnologias Utilizadas
Tecnologia	Uso
Python 3.x	Linguagem principal
BeautifulSoup4	Análise de HTML / raspagem de dados
Requests	Requisições HTTP
OpenCV	Detecção de cor via cluster k-means
PyMuPDF (fitz)	Extração de imagens de PDF
Pytesseract	OCR para leitura de texto em PDFs
Pillow (PIL)	Manipulação de dados
📁 Estrutura do Projeto
scraping-robot/
│
├── main.py                   # Ponto de entrada principal
├── extrator.py               # Extrai imagens dos produtos via scraping
├── crawler.py                # Lê HTML local e coleta links de produtos
├── downloader.py             # Baixa imagens individualmente
├── download_by_product.py    # Scraping completo por produto (cor já no site)
├── session_manager.py        # Gerencia sessão HTTP com headers realistas
├── utils.py                  # Funções utilitárias (limpeza de nomes)
├── rename_by_color.py        # Renomeia imagens por cor via k-means
├── generate_products.py      # Gera products.js para o site
│
├── pdf_imagens.py            # Converte páginas de PDF em imagem
├── leitor_pdf.py             # Lê e extrai texto de PDFs
├── extrair_imagens_pdf.py    # Extrai imagens embutidas de PDFs
├── python_script.py          # OCR + extração de imagens por página de PDF
│
├── .env.example              # Template de variáveis de ambiente
├── .gitignore                # Exclui arquivos sensíveis e saídas geradas
└── README.md
⚙️ Como Usar
1. Clone o repositório e instale as dependências
bash
Cópia
git clone https://github.com/seu-usuario/scraping-robot.git
 cd scraping-robot
pip install requests beautifulsoup4 opencv-python pillow pymupdf pytesseract
2. Configure como variáveis ​​de ambiente
bash
Cópia
cp .env.example . env
Edite o .envcom os dados reais:

ambiente
Cópia
TARGET_BASE_URL=https://URL_DO_SITE_ALVO/
CATALOG_PDF_PATH=nome_do_catalogo.pdf
3. Fluxo de uso – Raspagem via site
bash
Cópia
# Passo 1: Salve a página HTML principal do site como pagina.html 
# Passo 2: Extraia os links dos produtos
python crawler.py

# Passo 3: Baixe as imagens organizadas por produto e cor
python download_by_product.py
# ou 
python main.py   # usa extrator.py com links_produtos.txt
4. Fluxo de uso — Extração via PDF
bash
Cópia
# Extrai imagens e núcleos diretamente do catálogo PDF
python python_script.py
5. Gere o catálogo para o site
bash
Cópia
python generate_products.py
 # Gera products.js pronto para usar no site
🔄 Fluxo Completo
pagina.html (HTML do site salvo)
     │
     ▼
crawler.py ──► links_produtos.txt
     │
     ▼
download_by_product.py
     │
     ▼
imagens_organizadas/
  └── NOME_PRODUTO/
        └── COR.png
     │
     ▼
generate_products.py ──► products.js (pronto pra o site)
🔒 Segurança
A URL do site alvo não está codificada — use variável de ambienteTARGET_BASE_URL
O arquivo pagina.html(HTML salvo do cliente) não deve ser confirmado — já está não.gitignore
Metadados de produtos específicos do cliente foram removidos degenerate_products.py
Use sempre .envpara dados sensíveis e nunca o comprometa
📌 Observações
O script rename_by_color.pyusa clustering k-means para detectar a cor predominante da imagem — útil quando o site não expõe o nome da cor diretamente
O download_by_product.pyé a abordagem mais confiável pois lê o nome da cor direto do HTML do produto, eliminando a necessidade de inferência
O atraso entre requisições ( time.sleep) está ativado para evitar sobrecarga no servidor
Desenvolvido como projeto de portfólio — automação de catálogo de produtos com Python.
