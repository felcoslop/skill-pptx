#!/usr/bin/env python3
"""Gera um QR code PNG (preto sobre branco, margem de 4 módulos) e confere se ele é lido de volta.
Uso: python make_qr.py "https://wa.me/5531999999999?text=Ol%C3%A1" saida.png [--size 672]
Requisitos: pip install qrcode pillow opencv-python-headless"""
import argparse, sys
import qrcode
from qrcode.constants import ERROR_CORRECT_M

ap = argparse.ArgumentParser(); ap.add_argument("url"); ap.add_argument("out"); ap.add_argument("--size", type=int, default=672)
a = ap.parse_args()
qr = qrcode.QRCode(error_correction=ERROR_CORRECT_M, border=4, box_size=10)
qr.add_data(a.url); qr.make(fit=True)
img = qr.make_image(fill_color="black", back_color="white").convert("RGB").resize((a.size, a.size))
img.save(a.out)
try:
    import cv2, numpy as np
    data, _, _ = cv2.QRCodeDetector().detectAndDecode(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR))
    if data != a.url: sys.exit(f"ERRO: o QR lido ({data!r}) difere da URL")
    print(f"ok: {a.out} (leitura conferida)")
except ImportError:
    print(f"ok: {a.out} (instale opencv-python-headless para conferir a leitura)")
