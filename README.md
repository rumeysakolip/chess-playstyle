# chess-playstyle

Lichess blitz oyunlarından oyuncu davranış özellikleri çıkarıp, satranç oyuncularının **oyun tarzlarını** veri madenciliği yöntemleriyle incelediğimiz Veri Madenciliği dersi projesi.

**Araştırma sorusu:** Hamlelerden ve oyun istatistiklerinden yararlanarak benzer oyun tarzlarına sahip oyuncuları otomatik olarak gruplandırabilir miyiz?

---

## Şu an neredeyiz?

| Aşama | Durum |
|---|---|
| 1. Veri toplama (aday havuzu + pilot çekim) | ✅ Tamam |
| 2. Özellik çıkarımı (pilot veri üzerinde) | ✅ Tamam |
| 3. Hedef değişkene karar (hocayla netleşecek) | ⏳ Sırada |
| 4. Ana veri çekimi (~800 oyuncu × ~150 oyun) | ⏳ Sırada |
| 5. Ön işleme, aykırı değer, ölçekleme | ⏳ |
| 6. 5 model + eşik seçimi + değerlendirme | ⏳ |
| 7. Rapor | ⏳ |

---

## Arkadaşım için: kim ne yaptı? (kısa anlatım)

**Senin yaptığın kısım** (`chess.ipynb`, `chess2.ipynb`; bu dosyalar olduğu gibi duruyor, temiz hali `notebooks/` içinde):
Lichess API bağlantısını kurdun, tek bir büyükustadan pilot veri çektin ve **örneklem yanlılığını** fark ettin (rakipler de hep üst seviye). Bunun üzerine turnuvalardan oyuncu toplamaya geçtin ve **1.282 oyunculuk aday havuzunu** Elo gruplarına ayırdın.

**Senin çalışmanın üzerine eklediklerim:**

1. **Notebook'ları düzenledim.** Aynı mantığı temiz başlıklarla `notebooks/01_veri_toplama.ipynb` içinde topladım. İçindeki `YENIDEN_CEK = False` ayarı sayesinde API'ye gitmeden kayıtlı dosyalarla çalışıyor, böylece ikimiz de aynı sonucu görüyoruz.
2. **Çok oyunculu pilot çekim yaptım:** Her Elo grubundan 2 oyuncu (toplam 10), her biri 150 oyun = **1.500 oyun**. Tekrarlanan oyun yok. Temizlikten sonra **1.419 oyun** kaldı.
3. **Veri kalitesini inceledim, önemli bulgular:**
   - Hamle başına süre bilgisi (`clocks`) **%100 dolu**, süre özellikleri hesaplanabilir.
   - Bilgisayar analizi (`analysis`) oyunların **%86,5'inde boş**. Bu yüzden ona güvenmiyoruz, oyun kalitesini hamlelerden kendimiz hesaplayacağız.
   - Boş `winner` değeri beraberlik demek, silmiyoruz.
   - Zaman kontrolleri karışık (çoğu 3+0 ve 5+0). Süreyi başlangıç süresine oranlıyoruz.
4. **Özellik çıkarımını yaptım** (`notebooks/02_ozellik_cikarimi.ipynb`): hamle ve saat verisinden 19 özellik (şah çekme oranı, taş alma oranı, rok, erken vezir, merkez piyon, hamle süresi, zaman baskısı, gambit...). Sonra her oyuncuyu tek satıra indirdim (15 sütunlu oyuncu profili).
5. **Dikkat edilecek nokta:** Pilotta bazı özellikler Elo ile güçlü ilişkili göründü (yalnızca 10 oyuncu, ana veride doğrulanacak). Doğruysa kümeleme "oyun tarzı" yerine "beceri seviyesini" bulabilir, bu yüzden Elo etkisini kontrol etmemiz gerekecek.

---

## Veri nerede?

Veri dosyaları GitHub'da **yok**, Drive'da:

📁 **[Drive klasörü](https://drive.google.com/drive/u/0/folders/1P9YaB8FkHJXQZvztZ5QjAEukc9Nuc8lv)**

Kullandığımız dosyalar: `aday_oyuncular.csv`, `turnuva_oyunculari.csv`, `pilot_satranc_oyunlari.csv`, `cok_oyunculu_pilot.csv`, `veri_cekme_raporu.csv`, `oyun_ozellikleri_pilot.csv`, `oyuncu_profilleri_pilot.csv`.

Kurallar:
- Drive'dan indirdiğin dosyaları proje içindeki **`data/`** klasörüne koy (bu klasör Git'e girmiyor).
- Bir veri dosyasını **üzerine yazma**; değişirse yeni sürüm adıyla yükle (`..._v2.csv`). Drive sürüm takibi yapmaz, sessizce değişen veri sonuçları da değiştirir.
- API'den yeniden çekersek sonuçlar farklı çıkar (güncel turnuvalar, oyuncuların son oyunları değişiyor). Bu yüzden veriyi **bir kişi çeker, dosyayı Drive'a yükler, diğeri onunla devam eder.**

---

## Nasıl çalıştırılır?

```bash
git clone https://github.com/rumeysakolip/chess-playstyle.git
cd chess-playstyle
pip install -r requirements.txt
# Drive'daki CSV dosyalarını data/ klasörüne indir
jupyter notebook
```

Notebook'ları sırayla çalıştır:
1. `notebooks/01_veri_toplama.ipynb`
2. `notebooks/02_ozellik_cikarimi.ipynb`

Python 3.11, pandas 3.x ile test edildi.

---

## Klasör yapısı

```
chess-playstyle/
├── README.md
├── requirements.txt
├── .gitignore
├── chess.ipynb               ← ilk çalışma (arkadaşımdan gelen hali, olduğu gibi duruyor)
├── chess2.ipynb              ← ilk çalışma + pilot denemeleri (ham hali, notebooks/ içindeki temizlenmiş sürümlerin kaynağı)
├── notebooks/
│   ├── 01_veri_toplama.ipynb
│   └── 02_ozellik_cikarimi.ipynb
└── data/                     ← Drive'dan indirilir, Git'te yok
```

---

## Çalışma kuralları

- İşe başlamadan önce `git pull`, bitirince `git add .` → `git commit -m "..."` → `git push`.
- Aynı anda **aynı notebook'u** düzenlemeyin; notebook çakışmaları çözmesi zor. Kim hangi notebook'ta çalışıyor önceden konuşalım.
- Yeni aşama = yeni numaralı notebook (`03_...`).

## Sıradaki adımlar

1. Hedef değişkeni hocayla netleştirmek (Elo grubu tahmini + kümeleme keşif için öneriliyor).
2. Ana veri çekimini yapmak (Elo gruplarından ~200'er oyuncu, 2400+ ayrı karşılaştırma grubu).
3. Ön işleme, aykırı değer analizi, ölçekleme.
4. 5 model (lineer regresyon, lojistik regresyon, sinir ağı, kNN, karar ağacı), eşik değeri seçimi ve karşılaştırma.
