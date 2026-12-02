#!/usr/bin/env python3
"""
Módulo "Ir Além": Extrator de Faturas e Comprovantes Fiscais (PDF Real e OCR).
Lê comprovantes reais em formato PDF (via pdftotext / pypdf / pdfplumber) e
imagens digitalizadas (via Tesseract OCR quando disponível), convertendo-os para
o esquema unificado de dados do pipeline de normalização da frota.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
PASTA_COMPROVANTES_PADRAO = BASE_DIR / "data" / "raw" / "comprovantes"


def _limpar_numero(valor_str):
    if not valor_str:
        return None
    s = valor_str.strip()
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def gerar_comprovantes_pdf_exemplo(pasta_saida=PASTA_COMPROVANTES_PADRAO, sobrescrever=False):
    """
    Gera dois comprovantes fiscais reais em formato PDF na pasta data/raw/comprovantes/
    para garantir reprodutibilidade imediata da leitura real de arquivos PDF.
    """
    pasta = Path(pasta_saida)
    pasta.mkdir(parents=True, exist_ok=True)

    exemplos = {
        "cupom_combustivel_sp_v04.pdf": """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><style>
body { font-family: 'Courier New', monospace; font-size: 11pt; margin: 24px; color: #111; }
.box { border: 1px solid #333; padding: 18px; max-width: 540px; }
h2 { font-size: 13pt; margin: 0 0 8px 0; border-bottom: 1px dashed #333; padding-bottom: 6px; }
p { margin: 4px 0; }
</style></head><body><div class="box">
<h2>CUPOM FISCAL ELETRONICO - SAT</h2>
<p>POSTO IPIRANGA RODOVIA ANHANGUERA KM 38</p>
<p>DATA: 14/08/2026 18:32:00</p>
<p>PLACA: SP-V04</p>
<p>PRODUTO: FLEX</p>
<p>QTDE: 52,50 LITROS</p>
<p>KM PERCORRIDO: 610 KM</p>
<p>PRECO UNIT: R$ 5,92</p>
<p><strong>VALOR TOTAL: R$ 310,80</strong></p>
<p>FORMA DE PAGAMENTO: CARTAO SEM PARAR EMPRESAS</p>
</div></body></html>""",
        "ticket_pedagio_sp_v12.pdf": """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><style>
body { font-family: 'Courier New', monospace; font-size: 11pt; margin: 24px; color: #111; }
.box { border: 1px solid #333; padding: 18px; max-width: 540px; }
h2 { font-size: 13pt; margin: 0 0 8px 0; border-bottom: 1px dashed #333; padding-bottom: 6px; }
p { margin: 4px 0; }
</style></head><body><div class="box">
<h2>RECIBO DE PASSAGEM - PEDAGIO ELETRONICO</h2>
<p>CONCESSIONARIA AUTOBAN S.A.</p>
<p>PRACA DE PEDAGIO CAMPO LIMPO PAULISTA - KM 39</p>
<p>DATA: 15/08/2026 11:20:14</p>
<p>TAG: SP-V12</p>
<p>CATEGORIA: 3 EIXOS</p>
<p><strong>TARIFA PAGA: R$ 36,60</strong></p>
<p>COBRANCA AUTOMATICA SEM PARAR EMPRESAS</p>
</div></body></html>""",
    }

    gerados = []
    tmp_dir = Path(tempfile.gettempdir())
    lo_prof_uri = (tmp_dir / "lo_prof_comprovantes").as_uri()

    for nome_pdf, html_conteudo in exemplos.items():
        destino_pdf = pasta / nome_pdf
        if destino_pdf.exists() and not sobrescrever:
            gerados.append(destino_pdf)
            continue

        stem = Path(nome_pdf).stem
        tmp_html = tmp_dir / f"{stem}.html"
        tmp_pdf = tmp_dir / f"{stem}.pdf"
        tmp_html.write_text(html_conteudo, encoding="utf-8")

        cmd = [
            "libreoffice",
            f"-env:UserInstallation={lo_prof_uri}",
            "--headless",
            "--convert-to", "pdf:writer_pdf_Export",
            "--outdir", str(tmp_dir),
            str(tmp_html),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not tmp_pdf.exists():
            raise RuntimeError(f"Falha ao gerar PDF {nome_pdf} via LibreOffice: {res.stderr}")

        shutil.copy2(tmp_pdf, destino_pdf)
        if tmp_html.exists():
            tmp_html.unlink()
        if tmp_pdf.exists():
            tmp_pdf.unlink()
        gerados.append(destino_pdf)

    return gerados


def extrair_texto_pdf(caminho_pdf):
    """
    Extrai texto real de um arquivo PDF utilizando pdftotext (Poppler),
    com fallback para bibliotecas Python (pypdf / pdfplumber) se disponíveis.
    """
    caminho = Path(caminho_pdf)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo PDF não encontrado: {caminho}")

    if shutil.which("pdftotext"):
        res = subprocess.run(
            ["pdftotext", "-layout", str(caminho), "-"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout

    try:
        from pypdf import PdfReader
        reader = PdfReader(str(caminho))
        texto = "\n".join(page.extract_text() or "" for page in reader.pages)
        if texto.strip():
            return texto
    except ImportError:
        pass

    try:
        import pdfplumber
        with pdfplumber.open(str(caminho)) as pdf:
            texto = "\n".join(page.extract_text() or "" for page in pdf.pages)
            if texto.strip():
                return texto
    except ImportError:
        pass

    raise RuntimeError(f"Não foi possível extrair texto do PDF {caminho}. Verifique se 'pdftotext' ou 'pypdf' está instalado.")


def extrair_texto_imagem(caminho_img):
    """
    Extrai texto de imagem digitalizada (.png/.jpg) usando pytesseract + PIL quando disponíveis.
    """
    caminho = Path(caminho_img)
    if not caminho.exists():
        raise FileNotFoundError(f"Arquivo de imagem não encontrado: {caminho}")

    try:
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        raise RuntimeError(
            "Leitura OCR de imagens requer 'pytesseract' e o binário 'tesseract-ocr'. "
            "Para comprovantes PDF nativos, utilize arquivos .pdf."
        ) from exc

    with Image.open(caminho) as img:
        return pytesseract.image_to_string(img, lang="por")


def extrair_dados_comprovante_texto(texto_comprovante, origem_dado="PDF_COMPROVANTE_DIGITAL", nome_arquivo=""):
    """
    Parser baseado em expressões regulares e heurísticas de extração para
    comprovantes fiscais reais lidos de PDF ou OCR de imagem.
    """
    padrao_valor = re.search(
        r"(?:VALOR\s+TOTAL|TARIFA\s+PAGA|TOTAL\s+A\s+PAGAR)\s*[:=]?\s*R?\$?\s*([0-9]+[.,][0-9]{2})",
        texto_comprovante,
        re.IGNORECASE,
    )
    if not padrao_valor:
        padrao_valor = re.search(
            r"(?:TOTAL|VALOR|TARIFA|R\$)\s*[:=]?\s*R?\$?\s*([0-9]+[.,][0-9]{2})",
            texto_comprovante,
            re.IGNORECASE,
        )

    padrao_placa_ou_veic = re.search(r"(?:VEICULO|PLACA|TAG)\s*[:=]?\s*([A-Z0-9\-]+)", texto_comprovante, re.IGNORECASE)
    padrao_data = re.search(r"(\d{2}[/\-]\d{2}[/\-]\d{4}|\d{4}[/\-]\d{2}[/\-]\d{2})", texto_comprovante)
    padrao_litros = re.search(r"([0-9]+[.,][0-9]{1,3})\s*(?:L|LITROS)\b", texto_comprovante, re.IGNORECASE)
    padrao_km = re.search(r"(?:KM\s*PERCORRIDO|ODOMETRO\s*PERCORRIDO)\s*[:=]?\s*([0-9]+(?:[.,][0-9]+)?)", texto_comprovante, re.IGNORECASE)
    padrao_eixos = re.search(r"([0-9]+)\s*EIXOS\b", texto_comprovante, re.IGNORECASE)

    valor = _limpar_numero(padrao_valor.group(1)) if padrao_valor else None
    identificador = padrao_placa_ou_veic.group(1).upper() if padrao_placa_ou_veic else "NAO_IDENTIFICADO"

    data_bruta = padrao_data.group(1) if padrao_data else "2026-08-01"
    if "/" in data_bruta:
        partes = data_bruta.split("/")
        data_iso = f"{partes[0]}-{partes[1]}-{partes[2]}" if len(partes[0]) == 4 else f"{partes[2]}-{partes[1]}-{partes[0]}"
    else:
        data_iso = data_bruta

    litros = _limpar_numero(padrao_litros.group(1)) if padrao_litros else None
    km_percorrido = _limpar_numero(padrao_km.group(1)) if padrao_km else None
    eixos = float(padrao_eixos.group(1)) if padrao_eixos else 1.0

    eh_combustivel = bool(litros or "POSTO" in texto_comprovante.upper() or "DIESEL" in texto_comprovante.upper() or "FLEX" in texto_comprovante.upper())
    tipo_despesa = "COMBUSTIVEL" if eh_combustivel else "PEDAGIO"
    subcategoria = "COMPROVANTE_PDF_COMBUSTIVEL" if eh_combustivel else "COMPROVANTE_PDF_PEDAGIO"

    estabelecimento = nome_arquivo if nome_arquivo else "COMPROVANTE_DIGITAL"
    for linha in texto_comprovante.splitlines():
        l_strip = linha.strip()
        if any(chave in l_strip.upper() for chave in ["POSTO", "CONCESSIONARIA", "PRACA", "OFICINA"]):
            estabelecimento = l_strip
            break

    chave_hash = f"{nome_arquivo}|{data_iso}|{identificador}|{tipo_despesa}|{valor}"
    hash_curto = hashlib.sha256(chave_hash.encode("utf-8")).hexdigest()[:8].upper()

    return {
        "transacao_id": f"PDF-{hash_curto}",
        "data": data_iso,
        "veiculo_id": identificador,
        "categoria_custo": tipo_despesa,
        "subcategoria": subcategoria,
        "valor_reais": valor,
        "quantidade": litros if eh_combustivel else eixos,
        "unidade_medida": "LITROS" if eh_combustivel else "EIXOS",
        "km_odometro": None,
        "km_percorrido": km_percorrido,
        "origem_dado": origem_dado,
        "estabelecimento_oficina": estabelecimento,
    }


def extrair_comprovante_arquivo(caminho_arquivo):
    """Lê um arquivo real (.pdf, .png, .jpg, .jpeg) e retorna o dicionário padronizado."""
    caminho = Path(caminho_arquivo)
    ext = caminho.suffix.lower()
    if ext == ".pdf":
        texto = extrair_texto_pdf(caminho)
        origem = "PDF_COMPROVANTE_DIGITAL"
    elif ext in {".png", ".jpg", ".jpeg"}:
        texto = extrair_texto_imagem(caminho)
        origem = "OCR_COMPROVANTE_IMAGEM"
    else:
        raise ValueError(f"Formato não suportado para extração: {ext}")

    return extrair_dados_comprovante_texto(texto, origem_dado=origem, nome_arquivo=caminho.name)


def extrair_pasta_comprovantes(pasta=PASTA_COMPROVANTES_PADRAO):
    """
    Percorre todos os comprovantes PDF/imagem de um diretório e retorna os
    registros normalizados para ingestão no pipeline da frota.
    """
    pasta_path = Path(pasta)
    if not pasta_path.exists() or not any(pasta_path.glob("*.pdf")):
        if pasta_path.resolve() == PASTA_COMPROVANTES_PADRAO.resolve():
            gerar_comprovantes_pdf_exemplo(pasta_path)
        else:
            return []

    arquivos = sorted(
        [p for p in pasta_path.iterdir() if p.is_file() and p.suffix.lower() in {".pdf", ".png", ".jpg", ".jpeg"}]
    )
    registros = []
    for arq in arquivos:
        registros.append(extrair_comprovante_arquivo(arq))
    return registros


def demonstrar_extracao(pasta=PASTA_COMPROVANTES_PADRAO):
    print("Executando leitura real de comprovantes PDF em:", pasta)
    gerar_comprovantes_pdf_exemplo(pasta)
    resultados = extrair_pasta_comprovantes(pasta)
    for idx, reg in enumerate(resultados, 1):
        print(f"\nComprovante Real {idx} Extraido:")
        print(json.dumps(reg, indent=2, ensure_ascii=False))
    return resultados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extrator real de comprovantes PDF/OCR Sem Parar")
    parser.add_argument("--gerar-exemplos", action="store_true", help="Gera/atualiza PDFs de exemplo")
    parser.add_argument("--arquivo", type=str, default=None, help="Caminho para um PDF ou imagem especifica")
    args = parser.parse_args()

    if args.gerar_exemplos:
        gerar_comprovantes_pdf_exemplo(sobrescrever=True)
    if args.arquivo:
        print(json.dumps(extrair_comprovante_arquivo(args.arquivo), indent=2, ensure_ascii=False))
    else:
        demonstrar_extracao()
