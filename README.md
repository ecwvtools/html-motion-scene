# HTML Motion Scene — Agent Skill

Agent Skill untuk membuat **satu berkas HTML** yang siap dipakai di tab **HTML Motion** MotionTools (`motiontools.id`): pratinjau, render video, dan antrean batch.

Skill ini mengunci bentuk kode yang dihasilkan agen supaya tidak perlu menebak aturan aplikasinya.

## Isi

```
SKILL.md                 # aturan + gaya kerja (dibaca agen)
references/
  animation-rules.md     # prinsip waktu, easing, komposisi
  recipes.md             # resep scene siap pakai
scripts/
  check_html.py          # validator aturan (exit 1 bila ada error)
templates/
  scene.html             # contoh loop 8 detik yang lolos validator
```

## Aturan inti

- Satu dokumen HTML utuh; CSS di `<style>`, JS di `<script>`, tanpa build step.
- Animasi digerakkan `window.renderFrameAtTime(t, progress)`; semua tampilan dihitung dari `t`.
- Deterministik: PRNG ber-seed, bukan `Math.random()`.
- Tanpa aset jaringan; font sistem; SVG/gambar inline.
- Latar transparan; hiasan latar sebagai lapisan tanpa elemen anak.
- Elemen yang banyak bergerak digambar ke satu `<canvas>`.
- Ukuran relatif (`vmin`, `%`), bukan px tetap 1920/3840.
- Loop mulus: keadaan akhir = keadaan awal.

## Pasang di Hermes

```bash
git clone https://github.com/ecwvtools/html-motion-scene.git
cp -r html-motion-scene ~/.hermes/skills/html-motion-scene
hermes skills list
```

Untuk agen lain (Claude Code, Codex, OpenCode), salin foldernya ke direktori skill masing-masing.

## Uji

```bash
python3 scripts/check_html.py templates/scene.html
```

Keluaran benar: `0 error, 0 peringatan` lalu `HASIL: LOLOS`.

## Lisensi

MIT — lihat `LICENSE`.
