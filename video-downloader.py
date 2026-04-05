import os
import re
from unicodedata import normalize
import yt_dlp

# ─────────────────────────────────────────
# ⚙️  CONFIGURAÇÕES — edite aqui
# ─────────────────────────────────────────
URL          = "https://www.youtube.com/watch?v=yze6NPKGGBU"  # cole o link aqui
DOWNLOAD_DIR = "/content/downloads"   # pasta de destino no Colab
QUALITY      = 1080   # resolução desejada: 720 | 1080 | 1440 | 2160 (4K)
VIDEO_CODEC  = "avc1"  # h264 (avc1)
AUDIO_FORMAT = "mp4a"  # aac (mp4a)

# ─────────────────────────────────────────
# 🛠️  Funções auxiliares

def name_sanitize(nome: str) -> str:
    """Remove acentos e substitui espaços por underscores."""
    sem_acento = normalize('NFKD', nome).encode('ASCII', 'ignore').decode()
    return sem_acento.replace(' ', '_')


def build_clean_path(title: str, ext: str = 'mp4') -> str:
    """Monta o caminho final do arquivo com nome limpo."""
    clean = name_sanitize(title)
    clean = re.sub(r'[<>:"/\\|?*;!]', '', clean)
    return os.path.join(DOWNLOAD_DIR, f"{clean}.{ext}")


def download(url: str) -> str:
    """
    Baixa um vídeo do YouTube e salva em DOWNLOAD_DIR.
    Retorna o caminho do arquivo baixado.
    """
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    fmt = f'bestvideo[height<={QUALITY}][vcodec^={VIDEO_CODEC}]+bestaudio[acodec^={AUDIO_FORMAT}]/bestvideo[height<={QUALITY}][vcodec^={VIDEO_CODEC}]+bestaudio/best[height<={QUALITY}]'

    ydl_opts = {
        'format': fmt,
        'merge_output_format': 'mp4',
        # 'noplaylist': True,   # baixa só o vídeo, ignora playlist/rádio
        'quiet': True,
        'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # Extrai metadados sem baixar
        info = ydl.extract_info(url, download=False)
        title = info.get('title', 'video')
        clean_path = build_clean_path(title)

        # Se já existe, pula o download
        if os.path.exists(clean_path):
            print(f"Arquivo já existe: {clean_path}")
            return clean_path

        print(f"Baixando: {title}")
        ydl.download([url])

        # Renomeia para o nome sanitizado, se necessário
        original_path = ydl.prepare_filename(info)
        # yt-dlp pode mudar a extensão após o merge
        if not os.path.exists(original_path):
            original_path = os.path.splitext(original_path)[0] + '.mp4'

        if not os.path.exists(original_path):
            raise FileNotFoundError("Vídeo não encontrado após o download.")

        if original_path != clean_path:
            os.rename(original_path, clean_path)

    print(f"Salvo em: {clean_path}")
    return clean_path
  
# Executar o download
caminho = download(URL)
print(f"\nArquivo disponível em: {caminho}")
