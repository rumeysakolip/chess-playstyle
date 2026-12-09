# chess-playstyle

Lichess satranç oyunlarından oyuncuların **oyun tarzını** çıkarıp benzer tarzdaki oyuncuları otomatik gruplamaya çalıştığımız Veri Madenciliği dersi projesi.

**Soru (ders konusu):** Satranç oyuncularının hamlelerinden ve oyun istatistiklerinden yararlanarak benzer oyun tarzlarına sahip oyuncuları otomatik olarak gruplandırabilir miyiz?

**Yaklaşım:** (1) Kümeleme ile tarz grupları arandı: bizim 461 oyuncu (3 özellik seti × 3 yöntem × 2 ön işlem) ve arkadaşımızın 200 oyuncusu. (2) Tarzın seviye (Elo) hakkında ne kadar bilgi taşıdığı 13 denetimli modelle ölçüldü.

**Kısa cevap:** Oyuncular **süre kullanımında** iki belirgin tarza ayrılıyor (K-Means, PCA sonrası silhouette 0,37; kararlı, bootstrap ARI 0,88; seviyeden bağımsız). **Hamle tarzında** net gruplar yok (ölçekli veride silhouette 0,17; arkadaşımızın çalışmasında 0,16-0,17). Silhouette 0,5'in altında, yani yapı orta düzeyde. Oyun özetleri seviye bilgisi de taşıyor: görülmemiş oyuncular için "Elo ≥ 1600 mü?" sorusunda **~%86 doğruluk (ROC-AUC 0.93)**, Elo'da ortalama **~170 puan** hata. Tek oyundan tahmin zayıf, **20 oyunu birleştirmek** işi çözüyor.

> **Teslim dosyası:** `notebooks/TESLIM_kumeleme_satranc_oyun_tarzi.ipynb` (kümeleme çalışması: ilk çalışma ve yeni sonuç).
> **Ek defter:** `notebooks/EK_seviye_tahmini_tum_calisma.ipynb` (tüm veri hazırlığı ve 13 denetimli modelle seviye tahmini).

---

## Durum

| Aşama | Durum |
|---|---|
| Veri toplama (461 oyuncu, 45.595 oyun) | ✅ |
| Özellik çıkarımı (24 özellik, 20 oyunluk pencereler) | ✅ |
| Kümeleme (arkadaşım) | ✅ |
| 13 model, 3 görev, karşılaştırma | ✅ |
| Eşik seçimi, sonuç ve yorum | ✅ |
| Teslim defteri (kümeleme) | ✅ |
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
| **`notebooks/TESLIM_kumeleme_satranc_oyun_tarzi`** | **Kümeleme defteri (teslim)** | birlikte |
| `notebooks/EK_seviye_tahmini_tum_calisma` | Tüm çalışmanın anlatımı (ek) | birlikte |

Not: Bazı numaralar iki defterde de var (`03`, `04`, `05`) ama dosya adları farklı, karışmıyor.

---

## Çalıştırma sırası

Sadece sonuçları görmek istiyorsan: veriyi `data/` içine koy, **`TESLIM_kumeleme_satranc_oyun_tarzi.ipynb`** (kümeleme) veya **`EK_seviye_tahmini_tum_calisma.ipynb`** (tam çalışma) dosyasını çalıştır (hızlı, birkaç dakika).

Her şeyi baştan üretmek istersen:

1. `03_ana_veri_toplama` (API'den çeker; **uzun sürer, sonuç değişir**, gerek yoksa atla, Drive'daki CSV'yi kullan)
2. `02b_ozellik_cikarimi_tam`
3. `07_tum_modeller` (13 model; en uzun adım)
4. `04_knn_agac`, `05_lineer_lojistik_sinir` (isteğe bağlı ayrıntı)
5. `06_karsilastirma`
6. `EK_seviye_tahmini_tum_calisma`, ardından `TESLIM_kumeleme_satranc_oyun_tarzi`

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
│   ├── TESLIM_kumeleme_satranc_oyun_tarzi.ipynb
│   └── EK_seviye_tahmini_tum_calisma.ipynb
├── sonuclar/                     ← model sonuçları (JSON)
├── docs/benzer_calismalar.md     ← benzer çalışmalar
└── data/                         ← Drive'dan indirilir, Git'te yok
```

---

## Ana sonuçlar (20 oyunluk pencere, oyuncuya göre 5 katlı çapraz doğrulama)

- Modeller baseline'ı açıkça geçiyor; **SVM** regresyon ve ikili görevde, **lojistik regresyon** 4 sınıfta en iyi. Farklar küçük.
- 4 sınıfta hataların yaklaşık %90'ı komşu Elo grubuna gidiyor.
- Kümeleme (bizim, 461 oyuncu): süre özellikleri PCA(3)+K-Means k=2 silhouette 0,367, ARI/NMI ≈ 0 (Elo'dan bağımsız), kümeler 158/303 oyuncu (yoğun / rahat süre kullanımı). Hamle tarzı ölçekli veride 0,165, kümeler kısmen Elo ile ilişkili (ARI ≈ 0,10).
- Kümeleme (arkadaşım, 200 oyuncu): silhouette 0,16–0,17 (DBSCAN 0,29), kümeler Elo ile örtüşmüyor.

## Sınırlılıklar

- Örneklem Lichess turnuva oyuncularından; tüm kullanıcıları temsil etmeyebilir. Elo 2500+ yok.
- Eşik, çapraz doğrulama tahminleriyle seçildi (hafif iyimser).
- Modeller arası farkların istatistiksel testi yapılmadı.
- Arkadaşımın bağımsız verisinde dış doğrulama yapılamadı (veri Drive'a yüklenemedi); gelecek çalışma.

## Çalışma kuralları

- Başlamadan `git pull`, bitirince `git add .` → `git commit -m "..."` → `git push`.
- Aynı defteri aynı anda düzenlemeyin.
