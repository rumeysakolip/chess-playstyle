# chess-playstyle

Lichess satranç oyunlarından oyuncunun **oyun stilini** çıkarıp, bu stilden oyuncunun **seviyesini (Elo)** tahmin etmeye çalıştığımız Veri Madenciliği dersi projesi.

**Soru:** Bir oyuncunun oyun stili (hamleleri, şah çekme sıklığı, hamle süreleri...) seviyesini ele veriyor mu?

**Kısa cevap:** Evet. Modelin hiç görmediği oyuncular için "Elo ≥ 1600 mü?" sorusunda **~%86 doğruluk (ROC-AUC 0.93)**, Elo değerinde ortalama **~170 puan** hata. Tek oyundan tahmin zayıf, **20 oyunu birleştirmek** işi çözüyor.

> **Teslim dosyası:** `notebooks/TESLIM_satranc_oyun_stili.ipynb` (tüm çalışma tek yerde anlatılıyor).

---

## Durum

| Aşama | Durum |
|---|---|
| Veri toplama (461 oyuncu, 45.595 oyun) | ✅ |
| Özellik çıkarımı (24 özellik, 20 oyunluk pencereler) | ✅ |
| Kümeleme (arkadaşım) | ✅ |
| 13 model, 3 görev, karşılaştırma | ✅ |
| Eşik seçimi, sonuç ve yorum | ✅ |
| Teslim defteri | ✅ |
| Sunum (16 Aralık) | ⏳ |

---

## Kim ne yaptı?

| Defter | Ne yapıyor | Kim |
|---|---|---|
| `chess.ipynb`, `chess2.ipynb` | İlk veri çekimi, 1.282 oyunculuk aday havuzu | arkadaşım |
| `notebooks/01_veri_toplama` | Yukarıdakinin temiz hali | birlikte |
| `notebooks/02_ozellik_cikarimi` | Pilot özellik çıkarımı | Rümeysa |
| `notebooks/03_ozellik_dogrulama` | Özelliklerin doğrulaması | arkadaşım |
| `notebooks/04_ana_veri_toplama` | Arkadaşımın ana veri toplaması (200 oyuncu) | arkadaşım |
| `notebooks/05_ana_ozellik_cikarimi` | Temizleme, profil, **kümeleme** | arkadaşım |
| `notebooks/03_ana_veri_toplama` | Bizim ana veri toplama (461 oyuncu) | Rümeysa |
| `notebooks/02b_ozellik_cikarimi_tam` | 24 özellik, pencere tablosu | Rümeysa |
| `notebooks/04_knn_agac`, `05_lineer_lojistik_sinir` | Hocanın 5 yönteminin ayrıntısı | Rümeysa |
| `notebooks/07_tum_modeller` | 13 modelin tek defterde çalıştırılması | Rümeysa |
| `notebooks/06_karsilastirma` | Karşılaştırma ve yorum | Rümeysa |
| **`notebooks/TESLIM_satranc_oyun_stili`** | **Hepsinin anlatımı (teslim)** | birlikte |

Not: Bazı numaralar iki defterde de var (`03`, `04`, `05`) ama dosya adları farklı, karışmıyor.

---

## Çalıştırma sırası

Sadece sonuçları görmek istiyorsan: veriyi `data/` içine koy, **`TESLIM_satranc_oyun_stili.ipynb`** dosyasını çalıştır (hızlı, birkaç dakika).

Her şeyi baştan üretmek istersen:

1. `03_ana_veri_toplama` (API'den çeker; **uzun sürer, sonuç değişir**, gerek yoksa atla, Drive'daki CSV'yi kullan)
2. `02b_ozellik_cikarimi_tam`
3. `07_tum_modeller` (13 model; en uzun adım)
4. `04_knn_agac`, `05_lineer_lojistik_sinir` (isteğe bağlı ayrıntı)
5. `06_karsilastirma`
6. `TESLIM_satranc_oyun_stili`

Ortak kodlar `notebooks/ortak.py` içinde. Her model sonucu `sonuclar/` klasörüne JSON olarak kaydedilir. **Seed her yerde 42.**

---

## Veri nerede?

CSV dosyaları GitHub'da **yok**, Drive'da:

📁 [Drive klasörü](https://drive.google.com/drive/u/0/folders/1P9YaB8FkHJXQZvztZ5QjAEukc9Nuc8lv)

İndirip `data/` klasörüne koy. Ana dosyalar:

| Dosya | İçerik |
|---|---|
| `ana_oyunlar_ham.csv` | Ham oyunlar (45.595 satır, 461 oyuncu) |
| `oyun_ozellikleri.csv` | Temizlenmiş oyunlar + özellikler (42.241) |
| `pencere_ozellikleri.csv` | 20 oyunluk pencereler (1.820 satır) **ana model verisi** |
| `oyuncu_profilleri.csv` | Oyuncu başına özet (461) |

Kurallar:
- Veri dosyasının **üzerine yazma**; değişirse yeni adla yükle (`..._v2.csv`).
- API'den yeniden çekersek sonuç değişir (Lichess hep son oyunları verir). Bu yüzden herkes aynı CSV'yi kullanır.

---

## Kurulum

```bash
git clone https://github.com/rumeysakolip/chess-playstyle.git
cd chess-playstyle
pip install -r requirements.txt
# Drive'daki CSV'leri data/ klasörüne indir
jupyter notebook
```

Python 3.11 ile test edildi.

---

## Klasör yapısı

```
chess-playstyle/
├── README.md
├── requirements.txt
├── chess.ipynb, chess2.ipynb     ← arkadaşımın ilk çalışması (olduğu gibi duruyor)
├── notebooks/
│   ├── ortak.py                  ← ortak fonksiyonlar (özellikler, çapraz doğrulama)
│   ├── 01 ... 07 defterleri
│   └── TESLIM_satranc_oyun_stili.ipynb
├── sonuclar/                     ← model sonuçları (JSON)
├── docs/benzer_calismalar.md     ← benzer çalışmalar
└── data/                         ← Drive'dan indirilir, Git'te yok
```

---

## Ana sonuçlar (20 oyunluk pencere, oyuncuya göre 5 katlı çapraz doğrulama)

- Modeller baseline'ı açıkça geçiyor; **SVM** regresyon ve ikili görevde, **lojistik regresyon** 4 sınıfta en iyi. Farklar küçük.
- 4 sınıfta hataların yaklaşık %90'ı komşu Elo grubuna gidiyor.
- Kümeleme (arkadaşım): silhouette düşük, kümeler Elo ile örtüşmüyor. Stil farkları seviyeden bağımsız eksenlerde.

## Sınırlılıklar

- Örneklem Lichess turnuva oyuncularından; tüm kullanıcıları temsil etmeyebilir. Elo 2500+ yok.
- Eşik, çapraz doğrulama tahminleriyle seçildi (hafif iyimser).
- Modeller arası farkların istatistiksel testi yapılmadı.
- Arkadaşımın bağımsız verisinde dış doğrulama yapılamadı (veri Drive'a yüklenemedi); gelecek çalışma.

## Çalışma kuralları

- Başlamadan `git pull`, bitirince `git add .` → `git commit -m "..."` → `git push`.
- Aynı defteri aynı anda düzenlemeyin.
