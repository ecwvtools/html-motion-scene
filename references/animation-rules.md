# Prinsip animasi untuk scene HTML

Catatan kerja saat menyusun gerak: waktu, easing, komposisi, dan kebiasaan yang membuat hasil terlihat mahal.

## 1. Semua dari satu fungsi waktu

Satu fungsi `frame(t, progress)` menggambar keadaan pada detik ke-`t`. Tidak ada akumulasi (`elapsed += dt`), tidak ada state yang tumbuh. Konsekuensinya: pratinjau, scrubbing, dan render video selalu menampilkan hal yang sama untuk `t` yang sama.

```js
function frame(t, p){
  var s = t / DUR;            // 0..1 per siklus
  el.style.opacity = (0.4 + 0.6 * Math.sin(s * Math.PI)).toFixed(3);
}
```

## 2. Tiga fase

| Fase | Durasi | Isi |
|---|---|---|
| Masuk | 0,4–0,8 dtk | elemen datang: opacity, geser kecil, skala |
| Tahan | 60–80% durasi | gerak halus (napas, orbit, kilau) |
| Keluar/loop | 0,3–0,6 dtk | kembali ke keadaan awal bila loop |

Scene yang hanya punya fase masuk akan terasa mati setelah detik pertama.

## 3. Easing

- Masuk: `cubic-bezier(.16, 1, .3, 1)` — cepat lalu mengendap.
- Perpindahan netral: `cubic-bezier(.22, 1, .36, 1)`.
- Bounce/elastis: `cubic-bezier(.34, 1.38, .64, 1)`, maksimal 8% overshoot.
- Di JS: `easeOutCubic(x) = 1 - Math.pow(1 - x, 3)`.

Gerak linear hanya untuk rotasi konstan atau loop mekanis (jarum jam, konveyor).

## 4. Stagger dan hierarki

- Selisih 40–80 ms per elemen; lebih dari 120 ms terasa lambat.
- Elemen terbesar bergerak paling akhir dan paling pelan.
- Satu scene = satu fokus. Kalau semua bergerak bersamaan, tidak ada yang menonjol.

## 5. Skala dan jarak

- Ukuran mengikuti `vmin`: judul 8–14 vmin, subjudul 2,4–4 vmin, label 1,6–2,2 vmin.
- Margin aman 8–10% dari tepi; teks jangan menempel bingkai.
- Naik-turun halus: 0,6–2 vmin. Lebih dari itu terasa gelisah.

## 6. Warna

- 1 warna aksen + 2 netral sudah cukup.
- Kontras teks terhadap latar minimal 4,5:1.
- Gunakan aksen untuk satu hal saja (garis, tombol, atau satu kata).

## 7. Loop

Loop yang mulus butuh periode yang membagi habis durasi. Semua fungsi berperiode bulat terhadap `DUR`:

```js
var s = t / DUR;                       // 1 siklus per durasi
var a = Math.sin(s * Math.PI * 2);     // 1 gelombang
var b = Math.sin(s * Math.PI * 4);     // 2 gelombang
```

Rotasi: `sudut = s * 360` derajat (satu putaran penuh per loop). Jangan pakai easing pada rotasi loop — hasilnya tersendat di sambungan.

## 8. Kebiasaan teknis

- Simpan referensi elemen sekali di awal (`var el = document.querySelector(...)`), bukan di dalam `frame`.
- Ubah `transform` dan `opacity`; hindari `width`, `top`, `left` yang memicu perhitungan layout.
- Untuk partikel: satu `<canvas>`, posisi dihitung dari `t`, bukan disimpan lalu ditambah.
- Teks tetap teks (bukan gambar) supaya tajam di semua resolusi.
