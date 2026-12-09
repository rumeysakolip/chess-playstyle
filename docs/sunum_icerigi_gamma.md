# Satranç Oyun Stilinden Oyuncu Seviyesi Tahmini

Veri Madenciliği Dersi Dönem Projesi · Lichess verisi · Rümeysa Kolip ve arkadaşı · 16 Aralık 2026

---

## Soru: Oyun stili seviyeyi ele veriyor mu?

- Platformlar Elo'yu birçok oyunun sonucuna bakarak hesaplar.
- Biz tersini soruyoruz: oyunun **nasıl** oynandığı (hamleler ve süreler) seviyeyi tahmin etmeye yeter mi?
- Üç görev: Elo değeri (regresyon), 4 Elo grubu, "Elo ≥ 1600 mü?" (ikili)

**Kısa cevap:** Evet. Hiç görülmemiş oyuncular için ikili görevde yaklaşık %86 doğruluk.

---

## Veri kaynağı: Lichess

- Açık platform, herkese açık API (CC0 lisans), anket ya da elle giriş yok
- İlk deneme: tek büyükusta → **örnekleme yanlılığı** (hep üst seviye)
- Çözüm: turnuvalardan **1.282 oyunculuk aday havuzu**, Elo gruplarına ayrıldı
- Ana örneklem: **461 oyuncu**, her birinden son 100 puanlı blitz oyunu → **45.595 oyun**
- Gruplar: 800-1199 · 1200-1599 · 1600-1999 · 2000+ (küçük grup birleştirildi), seed = 42

---

## Veri güvenilirliği

- Kaynak: platformun kendi kayıtları, tekrar eden oyun yok
- Sınırlar: turnuva oyuncuları tüm kullanıcıları temsil etmeyebilir, Elo aralığı 721-2487 (2500+ yok)
- Arkadaşımın bağımsız toplaması (200 oyuncu, ~37 bin temiz oyun) benzer temizleme oranını verdi: iki toplama tutarlı

---

## Temizleme: 45.595 → 42.241 oyun

| Adım | Kalan |
|---|---|
| Ham | 45.595 |
| Sadece standart satranç | 44.489 |
| Başlamamış oyunlar çıkar | 43.428 |
| Hamle metni boş olanlar çıkar | 43.372 |
| En az 20 yarım hamle | 42.241 |

---

## 24 özellik: oyuncu nasıl oynuyor?

- **Hamle metninden:** şah çekme oranı, taş alma oranı, rok, erken vezir, merkez piyonu, taş türü payları
- **Saat verisinden:** hamle başına süre, zaman baskısı, hızlı hamle payı, oyun sonunda kalan süre
- Hepsi **oran** (oyun uzunluğu farklı olduğu için)
- **Sızıntı önlemi:** Elo ve rakibin Elo'su özelliklerde yok

---

## Kritik karar: 20 oyunluk pencere

- Tek oyun gürültülü: iyi oyuncu da kötü oyun oynar
- Her oyuncunun oyunları 20'şerli bloklara bölündü → **1.820 satır**
- Tek oyun: R² 0.27, hata ~250 Elo
- 20 oyun: R² 0.62, hata ~179 Elo (lineer regresyon)

**Birkaç oyunu birleştirmek, en büyük kazanç.**

---

## Kümeleme (denetimsiz): seviyeyi bulamadı

- K-Means (silhouette 0.164), Hiyerarşik (0.171), DBSCAN (0.291; 49 oyuncu gürültü)
- Silhouette düşük: belirgin ayrı gruplar yok
- Kümeler Elo ile örtüşmüyor, oyuncuları ayıran eksenler seviyeyle ilgili değil
- Bu yüzden asıl hedef için **denetimli** yöntemlere geçtik

---

## Değerlendirme düzeni: dürüst ölçüm

- **Oyuncuya göre gruplanmış 5 katlı çapraz doğrulama:** test oyuncuları eğitimde hiç yok
- Ölçekleme ve eksik doldurma yalnızca eğitim verisiyle (Pipeline)
- Hiperparametreler iç çapraz doğrulama ile seçildi (test verisine bakılmadı)
- Baseline: hiçbir şey öğrenmeyen model
- 13 model: hocanın 5 yöntemi (lineer, lojistik, sinir ağı, kNN, karar ağacı) + Ridge, Lasso, SVM, Random Forest, Gradient Boosting, Naive Bayes, LDA

---

## Sonuçlar: Elo değeri tahmini (regresyon)

| Model | MAE (Elo puanı) | R² |
|---|---|---|
| SVM | 168 | 0.65 |
| Gradient Boosting | 174 | 0.62 |
| Lineer regresyon | 179 | 0.62 |
| Sinir ağı | 193 | 0.54 |
| kNN | 216 | 0.45 |
| Karar ağacı | 211 | 0.44 |
| Baseline | 307 | 0.00 |

Basit doğrusal model ile karmaşık modeller yakın: veri küçük, ilişki büyük ölçüde doğrusal.

---

## Sonuçlar: "Elo ≥ 1600 mü?" (ikili)

| Model | ROC-AUC | Doğruluk |
|---|---|---|
| SVM | 0.926 | %85.6 |
| Lojistik regresyon | 0.920 | %85.0 |
| Sinir ağı | 0.905 | %84.4 |
| kNN | 0.886 | %77.6 |
| Karar ağacı | 0.839 | %75.6 |
| Baseline | 0.500 | %58.5 |

Eşik: F1'i en yüksek yapan eşik seçildi (SVM 0.41, lojistik 0.54, karar ağacı 0.28). 0.5 her modelde en iyisi değil.

---

## Sonuçlar: 4 Elo grubu

| Model | Doğruluk | macro-F1 |
|---|---|---|
| Lojistik regresyon | %59.1 | 0.58 |
| SVM | %57.8 | 0.56 |
| Sinir ağı | %55.1 | 0.54 |
| Karar ağacı | %48.1 | 0.47 |
| kNN | %47.5 | 0.43 |
| Baseline | %22.7 | 0.18 |

Toplam 745 hatanın **%90'ı (669) komşu gruba** gidiyor: model "yakın" tahmin ediyor.

---

## Ana bulgular

1. Oyun stili seviyeyi büyük ölçüde ele veriyor (ROC-AUC 0.93, ~170 Elo hata)
2. **Veriyi 20 oyunda toplamak**, model seçiminden daha etkili
3. Basit modeller (lojistik, SVM) en iyiler arasında, farklar küçük
4. Denetimsiz kümeleme seviyeyi bulamadı, denetimli yöntem gerekli

---

## Sınırlılıklar ve gelecek çalışma

- Örneklem turnuva oyuncularından, 2500+ Elo yok
- Eşik, çapraz doğrulama tahminleriyle seçildi (hafif iyimser)
- Modeller arası farklar istatistiksel olarak test edilmedi
- İlk hamlede Lichess saati işlemediği için süre özelliğinde küçük sabit sapma
- Gelecek: arkadaşımın bağımsız verisinde doğrulama, motor analizi özellikleri, bullet/rapid

---

## Benzer çalışmalar ve farkımız

- Literatürde satranç beceri tahmini genelde motor analizi ve tek oyun üzerine kurulu
- Bizim farkımız: yalnızca hamle metni ve saat verisi, **20 oyunluk pencere**, oyuncuya göre ayrılmış doğrulama, 13 modelin aynı düzende karşılaştırması
- Denetimli + denetimsiz yaklaşımın birlikte kullanılması

---

## Teşekkürler

Sorularınız?

Kod ve veri: github.com/rumeysakolip/chess-playstyle
