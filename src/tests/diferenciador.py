import cv2
import numpy as np
import os
import glob

# ================= CONFIGURAÇÃO =================
PASTA_ENTRADA = "mapas_artico_historico"
PASTA_SAIDA = "paineis_evolucao_rg"
os.makedirs(PASTA_SAIDA, exist_ok=True)

# Ajuste de Sensibilidade (0 a 255)
# Aumente (ex: 40) para ver apenas grandes mudanças. 
# Diminua (ex: 15) para ver detalhes sutis.
LIMIAR_RUIDO = 25 

# Layout
GAP = 40
MARGEM_TOP = 100 # Aumentei um pouco para caber titulos grandes
COR_FUNDO = (255, 255, 255) # Branco
COR_TEXTO = (0, 0, 0)       # Preto
# ================================================

def gerar_painel_evolucao():
    print(f"\n--- Gerando Mapa de Evolução (Vermelho/Verde) ---")
    
    # 1. Busca Automática de Arquivos de Setembro (Pico do verão)
    # Padrão: qualquer coisa que termine em _09.png
    busca = os.path.join(PASTA_ENTRADA, "*_09.png")
    arquivos = sorted(glob.glob(busca))

    if len(arquivos) < 2:
        print(f"[ERRO] Preciso de pelo menos 2 mapas de Setembro na pasta '{PASTA_ENTRADA}'.")
        print("Encontrados:", len(arquivos))
        return

    # Pega o primeiro (mais antigo) e o último (mais novo)
    caminho_antigo = arquivos[0]
    caminho_novo = arquivos[-1]

    print(f"Comparando: {os.path.basename(caminho_antigo)}  vs  {os.path.basename(caminho_novo)}")

    # 2. Carrega Imagens
    img1_color = cv2.imread(caminho_antigo)
    img2_color = cv2.imread(caminho_novo)

    if img1_color is None or img2_color is None:
        print("Erro ao ler as imagens.")
        return

    # Garante mesmo tamanho (Resize no novo para bater com o antigo)
    if img1_color.shape != img2_color.shape:
        print("Aviso: Redimensionando imagem nova para coincidir com a antiga.")
        img2_color = cv2.resize(img2_color, (img1_color.shape[1], img1_color.shape[0]))

    # 3. Processamento Matemático
    # Converte para Cinza
    img1_gray = cv2.cvtColor(img1_color, cv2.COLOR_BGR2GRAY)
    img2_gray = cv2.cvtColor(img2_color, cv2.COLOR_BGR2GRAY)

    # A. O que "Nasceu" (Verde): Está na Nova, mas não estava na Antiga
    diff_ganho = cv2.subtract(img2_gray, img1_gray)
    
    # B. O que "Morreu" (Vermelho): Estava na Antiga, sumiu na Nova
    diff_perda = cv2.subtract(img1_gray, img2_gray)

    # C. Limpeza de Ruído (Threshold)
    _, mask_ganho = cv2.threshold(diff_ganho, LIMIAR_RUIDO, 255, cv2.THRESH_BINARY)
    _, mask_perda = cv2.threshold(diff_perda, LIMIAR_RUIDO, 255, cv2.THRESH_BINARY)
    
    # Aplica a máscara para deixar o fundo preto puro
    ganho_limpo = cv2.bitwise_and(diff_ganho, diff_ganho, mask=mask_ganho)
    perda_limpa = cv2.bitwise_and(diff_perda, diff_perda, mask=mask_perda)

    # D. Aumenta o Contraste Visual (Multiplica brilho)
    fator_brilho = 2.0
    ganho_visivel = cv2.convertScaleAbs(ganho_limpo, alpha=fator_brilho, beta=0)
    perda_visivel = cv2.convertScaleAbs(perda_limpa, alpha=fator_brilho, beta=0)

    # E. Montagem do Canal RGB (Merge)
    # OpenCV usa BGR -> Canal Azul (0), Canal Verde (Ganho), Canal Vermelho (Perda)
    canal_vazio = np.zeros_like(img1_gray)
    img_evolucao = cv2.merge([canal_vazio, ganho_visivel, perda_visivel])

    # 4. Montagem do Painel
    h, w, c = img1_color.shape
    largura_total = (w * 3) + (GAP * 4)
    altura_total = h + MARGEM_TOP + GAP
    
    painel = np.ones((altura_total, largura_total, 3), dtype=np.uint8) * 255

    # Coordenadas X
    x1 = GAP
    x2 = x1 + w + GAP
    x3 = x2 + w + GAP
    y = MARGEM_TOP

    # Cola as imagens
    painel[y:y+h, x1:x1+w] = img1_color
    painel[y:y+h, x2:x2+w] = img2_color
    painel[y:y+h, x3:x3+w] = img_evolucao

    # 5. Textos e Legendas
    fonte = cv2.FONT_HERSHEY_SIMPLEX
    nome_antigo = os.path.basename(caminho_antigo).replace(".png", "").replace("ais_artico_", "")
    nome_novo = os.path.basename(caminho_novo).replace(".png", "").replace("ais_artico_", "")

    # Títulos das Imagens
    cv2.putText(painel, f"ANTIGO: {nome_antigo}", (x1, MARGEM_TOP-30), fonte, 0.8, COR_TEXTO, 2)
    cv2.putText(painel, f"RECENTE: {nome_novo}", (x2, MARGEM_TOP-30), fonte, 0.8, COR_TEXTO, 2)
    cv2.putText(painel, "MAPA DE DIFERENCA (EVOLUCAO)", (x3, MARGEM_TOP-30), fonte, 0.7, COR_TEXTO, 2)

    # Legenda Explicativa (Colorida)
    cv2.putText(painel, "[ VERDE ] = NOVAS ROTAS (Expansao)", (x3, MARGEM_TOP-60), fonte, 0.5, (0, 150, 0), 2)
    cv2.putText(painel, "[ VERMELHO ] = Rotas Desativadas", (x3, MARGEM_TOP-10), fonte, 0.5, (0, 0, 200), 2)

    # Salvar
    nome_saida = f"Painel_Evolucao_{nome_antigo}_vs_{nome_novo}.jpg"
    caminho_final = os.path.join(PASTA_SAIDA, nome_saida)
    
    cv2.imwrite(caminho_final, painel, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
    print(f"Painel salvo com sucesso: {caminho_final}")

    # (Opcional) Mostra na tela se quiser
    # cv2.imshow("Painel", cv2.resize(painel, (0,0), fx=0.5, fy=0.5))
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()

if __name__ == "__main__":
    gerar_painel_evolucao()