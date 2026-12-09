# Resep scene HTML Motion

Semua resep memakai pola yang sama: satu `frame(t)`, `window.renderFrameAtTime = frame`, dan loop pratinjau yang berhenti saat proses render berjalan.

## 1. Kinetic type (judul pecah per huruf)

```js
var letters = [].slice.call(document.querySelectorAll('.word span'));
function frame(t, p){
  var s = t / 8;
  for (var i = 0; i < letters.length; i++){
    var ph = s * Math.PI * 4 + i * 0.5;
    letters[i].style.transform = 'translateY(' + (-1.4 * Math.sin(ph)).toFixed(3) + 'vmin) rotate(' + (2 * Math.cos(ph)).toFixed(2) + 'deg)';
  }
}
```

Gunakan `display:flex` + `span` per huruf; jangan `innerHTML` per frame.

## 2. Logo reveal sekali jalan (masuk → tahan)

```js
function frame(t, p){
  var a = Math.min(1, t / 0.8);            // masuk 0,8 dtk
  var e = 1 - Math.pow(1 - a, 3);          // ease-out cubic
  lockup.style.opacity = e.toFixed(3);
  lockup.style.transform = 'translateY(' + ((1 - e) * 3).toFixed(3) + 'vmin) scale(' + (0.92 + 0.08 * e).toFixed(4) + ')';
}
```

Untuk stok, tambahkan siklus halus setelah tahan supaya loop tidak terasa mati; atau pakai versi periodik (resep 4).

## 3. Particle field di satu canvas

```js
var cv = document.getElementById('fx'), ctx = cv.getContext('2d');
function seed(n){ var x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
var parts = [];
for (var i = 0; i < 400; i++) parts.push({x: seed(i + 1), y: seed(i + 101), r: 1 + seed(i + 201) * 3, v: 0.04 + seed(i + 301) * 0.2});
function frame(t, p){
  var W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);
  for (var i = 0; i < parts.length; i++){
    var q = parts[i], y = (q.y - q.v * t) % 1; if (y < 0) y += 1;
    ctx.globalAlpha = 0.4 + 0.4 * Math.sin(t * 2 + i);
    ctx.fillStyle = '#FF5A3C';
    ctx.beginPath(); ctx.arc(q.x * W, (1 - y) * H, q.r * (W / 1920), 0, 6.2832); ctx.fill();
  }
  ctx.globalAlpha = 1;
}
```

Ukuran canvas diset saat mount dan saat `resize`; jangan ubah `width/height` tiap frame (memaksa alokasi ulang).

## 4. Loop abstrak mulus (periodik)

```js
function frame(t, p){
  var s = t / 10, tau = Math.PI * 2;
  ring.setAttribute('transform', 'rotate(' + (s * 360) + ' 300 300)');
  dot.setAttribute('cx', (300 + Math.cos(s * tau) * 200).toFixed(2));
  dot.setAttribute('cy', (300 + Math.sin(s * tau) * 200).toFixed(2));
  rule.style.transform = 'scaleX(' + (0.6 + 0.3 * Math.sin(s * tau * 2)).toFixed(4) + ')';
}
```

Semua fungsi berperiode bulat terhadap `DUR` → frame terakhir identik dengan frame pertama.

## 5. Grid/garis dekoratif

Buat di CSS (satu raster), bukan digambar ulang tiap frame:

```css
.grid{position:absolute;inset:0;pointer-events:none;opacity:.18;
  background-image:linear-gradient(rgba(255,255,255,.35) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(255,255,255,.35) 1px,transparent 1px);
  background-size:8vmin 8vmin}
```

Grid seperti ini tidak punya anak elemen, jadi tidak dinetralkan.
