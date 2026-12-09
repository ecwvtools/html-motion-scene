#!/usr/bin/env python3
"""Validator kontrak HTML Motion (MotionTools).

Pakai: python3 check_html.py berkas.html [--json]
Exit: 0 = lolos (mungkin ada peringatan), 1 = ada ERROR, 2 = berkas tidak ada.
"""
import json
import re
import sys
from pathlib import Path


def validate(src: str):
    checks = []

    def add(level, code, message):
        checks.append({"level": level, "code": code, "message": message})

    low = src.lower()

    # --- Struktur -----------------------------------------------------
    if not re.search(r"<!doctype\s+html", low):
        add("error", "doctype", "Tidak ada <!DOCTYPE html>")
    for tag, close in (("<html", "</html>"), ("<head", "</head>"), ("<body", "</body>")):
        if tag not in low or close not in low:
            add("error", "struktur", f"Tidak lengkap: {tag}> / {close}>")
    for tag in ("script", "style"):
        if len(re.findall(rf"<{tag}\b", low)) != len(re.findall(rf"</{tag}>", low)):
            add("error", "tag", f"Tag <{tag}> tidak seimbang")

    # --- Hook render --------------------------------------------------
    if "renderframeeattime" in low:
        add("error", "hook-typo", "Salah ketik: renderFrameattTime")
    elif not re.search(r"renderFrameAtTime", src):
        add("error", "hook", "Tidak ada renderFrameAtTime — animasi tidak bisa dirender per frame")
    elif not re.search(r"renderFrameAtTime\s*=", src):
        add("error", "hook-assign", "renderFrameAtTime ada tetapi tidak di-assign (window.renderFrameAtTime = frame)")

    # --- Determinisme -------------------------------------------------
    if re.search(r"Math\.random\s*\(", src):
        add("error", "random", "Math.random() ditemukan — pakai PRNG ber-seed")

    # --- Aset / IO jaringan -------------------------------------------
    net_patterns = [
        (r"<script[^>]+src\s*=", "script src eksternal"),
        (r"<link[^>]+href\s*=", "<link href> eksternal"),
        (r"@import", "@import CSS"),
        (r"url\(\s*['\"]?https?:", "url(http...) di CSS"),
        (r"<img[^>]+src\s*=\s*['\"]?(https?:)?//", "<img> dari jaringan"),
        (r"\bfetch\s*\(", "fetch()"),
        (r"XMLHttpRequest", "XMLHttpRequest"),
        (r"<iframe", "<iframe> di dalam scene"),
    ]
    for pat, label in net_patterns:
        if re.search(pat, src, re.I):
            add("error", "jaringan", f"Aset/IO jaringan: {label}")

    # --- Perilaku berbahaya -------------------------------------------
    for pat, label in [
        (r"document\.write\s*\(", "document.write()"),
        (r"\balert\s*\(", "alert()"),
        (r"window\.top\b", "akses window.top"),
        (r"window\.parent\b", "akses window.parent"),
        (r"location\.(href|assign|replace)\s*[=(]", "navigasi location"),
    ]:
        if re.search(pat, src):
            add("error", "keamanan", f"Dilarang: {label}")

    # --- Pratinjau ----------------------------------------------------
    if re.search(r"requestAnimationFrame\s*\(", src) and "__vrCapture" not in src:
        add("warning", "preview-guard", "Ada rAF tanpa guard __vrCapture — loop pratinjau bisa ikut berjalan saat render")

    # --- Latar & tinggi -----------------------------------------------
    if not re.search(r"background[^;\n]*transparent", low):
        add("warning", "latar", "Tidak ada background:transparent — pastikan opsi Latar studio tetap terlihat")
    body_rule = re.search(r"(?:html\s*,\s*body|body)[^{]*\{([^}]*)\}", low)
    if not body_rule or "height" not in body_rule.group(1) or "100%" not in body_rule.group(1):
        add("warning", "tinggi", "html,body tanpa height:100% — panggung bisa terpotong")

    # --- Ukuran tetap --------------------------------------------------
    if re.search(r"\b(1920|3840)\s*px\b", src):
        add("warning", "ukuran-px", "Ukuran px tetap 1920/3840 — gunakan vmin/% agar rapi di semua rasio")

    # --- Kata yang ditandai QC studio ---------------------------------
    banned = [w for w in ("stock", "watermark", "sample", "preview") if re.search(rf"\b{w}", src, re.I)]
    if banned:
        add("warning", "kata-terlarang", "Kata yang sebaiknya dihindari: " + ", ".join(banned))

    return checks


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("Pakai: python3 check_html.py berkas.html [--json]")
        return 2
    path = Path(args[0])
    if not path.exists():
        print(f"Berkas tidak ditemukan: {path}")
        return 2

    checks = validate(path.read_text(encoding="utf-8", errors="replace"))
    errors = [c for c in checks if c["level"] == "error"]
    warnings = [c for c in checks if c["level"] == "warning"]

    if "--json" in sys.argv:
        print(json.dumps({"file": str(path), "errors": errors, "warnings": warnings}, ensure_ascii=False, indent=2))
    else:
        print(f"{path.name}: {len(errors)} error, {len(warnings)} peringatan")
        for c in errors:
            print(f"  ERROR   [{c['code']}] {c['message']}")
        for c in warnings:
            print(f"  warning [{c['code']}] {c['message']}")
        print("HASIL:", "LOLOS" if not errors else "GAGAL")

    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
