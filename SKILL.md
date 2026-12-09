---
name: html-motion-scene
description: "Buat scene HTML Motion untuk MotionTools, deterministik."
version: 1.0.0
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [motiontools, html, animation, microstock, canvas]
author: Rajab Amali
license: MIT
---

# Scene HTML Motion untuk MotionTools

Panduan membuat **satu berkas HTML** yang siap dipakai di tab **HTML Motion** MotionTools: pratinjau langsung, render video (MP4/WebM/MOV/PNG), dan antrean batch.

Dipakai oleh siapa saja yang ingin membuat animasi HTML tanpa menebak-nebak aturan aplikasinya.

## Kapan dipakai

- Membuat scene baru: judul kinetik, logo reveal, loop abstrak, particle field.
- Memperbaiki berkas yang di pratinjau diam atau gelap, gerakannya patah, atau hasil render berbeda dari pratinjau.
- Menyiapkan aset video untuk stok (Adobe Stock dan sejenisnya).

## Aturan wajib

1. **Satu dokumen utuh**: `<!DOCTYPE html>`, CSS di `<style>`, JS di `<script>`. Tanpa build step, tanpa `type="module"`, tanpa `import`.
2. **Fungsi animasi**: `window.renderFrameAtTime = function(t, progress)` — `t` detik, `progress` 0..1. Aplikasi memanggilnya untuk setiap frame saat render, jadi semua tampilan harus dihitung dari `t`.
3. **Loop pratinjau**: gerakkan pratinjau dengan `requestAnimationFrame`. Saat render, aplikasi memanggil `renderFrameAtTime` untuk tiap frame, jadi loop pratinjau tidak ikut dipakai.
4. **Deterministik**: angka acak memakai PRNG ber-seed, bukan `Math.random()`. Hasil render harus sama setiap kali diulang.
5. **Tanpa aset luar**: font sistem, gambar/SVG inline (data URI atau markup). Tidak ada `fetch`, `@import`, `<script src>`, `<link href>`, atau `<img src="http…">`.
6. **Latar transparan**: `html,body{background:transparent}`. Latar video diatur di aplikasi. Hiasan latar dibuat sebagai lapisan tanpa elemen anak.
7. **Hemat elemen**: elemen yang banyak bergerak digambar ke satu `<canvas>`. Ratusan elemen DOM membuat render lambat karena setiap elemen diproses ulang tiap frame.
8. **Ukuran relatif**: `vmin`, `%`, atau ukuran canvas dari `innerWidth/innerHeight` — bukan px tetap 1920/3840. Satu scene harus rapi di 16:9, 9:16, dan 1:1.
9. **Teks nyata** lebih tajam daripada gambar teks. Jangan menulis kata `stock`, `watermark`, `sample`, atau `preview` di mana pun dalam berkas.
10. **Loop mulus**: `frame(0)` sama dengan `frame(DUR)`. Pakai fungsi periodik (sin, modulo) atau rancang akhir yang identik dengan awal.

## Kerangka wajib

```html
<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{width:100%;height:100%;overflow:hidden;background:transparent}
  .stage{position:relative;width:100%;height:100%;display:flex;align-items:center;justify-content:center}
</style>
</head>
<body>
  <div class="stage"><!-- isi scene --></div>
  <script>
  (function(){
    var DUR = 8; // detik; samakan dengan durasi yang dipilih
    function frame(t, progress){ /* hitung semua dari t */ }
    window.renderFrameAtTime = frame;

    var t0 = performance.now();
    (function tick(now){
      var t = (now - t0) / 1000;
      frame(t, (t % DUR) / DUR);
      requestAnimationFrame(tick);
    })(t0);
  })();
  </script>
</body>
</html>
```

Contoh lengkap: `templates/scene.html`.

## Gaya gerak

- Tiga fase: **masuk** (0,4–0,8 dtk), **tahan**, **keluar/loop**. Hindari gerak linear dari awal sampai akhir.
- Easing: `cubic-bezier(.16,1,.3,1)` (expo-out), `(.22,1,.36,1)` (quint-out), `(.34,1.38,.64,1)` (back/elastic). Overshoot maksimal 8%.
- Stagger 40–80 ms per elemen; elemen utama bergerak sedikit lebih lambat daripada pendukungnya.
- Tipografi: judul 8–14 vmin, subjudul 2,4–4 vmin, label 1,6–2,2 vmin.
- Kontras teks minimal 4,5:1; margin aman 8–10% dari tepi; tanpa kedip cepat.

## Kinerja

- Di atas ±50 elemen bergerak, pindahkan ke satu `<canvas>`; biaya render naik mengikuti jumlah elemen.
- Hindari `filter: blur()` dan bayangan besar di area luas — perkecil area atau pakai gradien statis CSS.
- Gradien latar cukup di CSS (di-raster sekali), jangan digambar ulang tiap frame.
- Ubah `canvas.width/height` hanya saat mulai dan saat ukuran jendela berubah.

## Untuk stok video

- ≥ 1080p, ≥ 30 fps, durasi 10–60 detik.
- Loop: frame terakhir menyambung frame pertama, tanpa lompatan atau kilat.
- Tanpa watermark, logo merek lain, atau teks acak.
- Tanpa getaran 1 px dan tanpa elemen terpotong di tepi.

## Format keluaran

1. Simpan sebagai `<nama-scene>.html`.
2. Sertakan spesifikasi singkat: durasi, rasio uji, palet, pola loop.
3. Jalankan validator sebelum menyerahkan:

```bash
python3 scripts/check_html.py <berkas>.html
```

## Checklist

- [ ] `renderFrameAtTime` ada dan di-assign ke `window`.
- [ ] Loop pratinjau memakai `requestAnimationFrame` dan menghentikan dirinya saat halaman tidak terlihat.
- [ ] Tanpa `Math.random`, tanpa aset jaringan, tanpa `document.write`/`alert`.
- [ ] Latar transparan; hiasan latar tanpa elemen anak.
- [ ] Sudah dicoba di 16:9 dan 9:16 (tidak terpotong, teks terbaca).
- [ ] Frame awal, tengah, dan akhir berbeda; untuk loop, akhir = awal.
- [ ] Validator: 0 error.

## Masalah umum

- **Panggung terpotong**: `html,body` harus `height:100%`.
- **Latar desain hilang**: pembungkus selebar layar yang berisi elemen lain diabaikan saat render; jadikan lapisan tanpa anak.
- **Animasi diam setelah detik pertama**: gerak sekali-jalan (masuk → berhenti) memang berhenti. Untuk loop, pakai pola periodik.
- **Hasil render berbeda dari pratinjau**: biasanya karena animasi menyimpan state (akumulasi waktu) alih-alih dihitung dari `t`.
- **Tepi gelap pada video transparan**: MOV RLE memakai straight alpha, ProRes 4444 premultiplied — jangan menukar keduanya.
- **CSS `@keyframes`** aman di Chromium, tetapi bisa statis di sebagian browser saat scene memakai canvas; gerakkan lewat inline style dari `renderFrameAtTime` agar hasilnya sama di mana pun.

## Referensi

- `references/animation-rules.md` — prinsip waktu, easing, dan komposisi.
- `references/recipes.md` — resep scene: kinetic type, logo reveal, particle canvas, loop periodik.
- `scripts/check_html.py` — validator aturan di atas.
- `templates/scene.html` — contoh loop 8 detik yang lolos validator.
