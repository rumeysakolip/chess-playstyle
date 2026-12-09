"""Ortak ayarlar ve yardımcı fonksiyonlar (tüm model defterleri bunu kullanır).

Kullanım (bir defterin ilk hücresinde):
    from ortak import *
"""
import json
import os
import time

import warnings

import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score,
                             mean_absolute_error, mean_squared_error,
                             precision_recall_curve, r2_score, roc_auc_score,
                             roc_curve)
from sklearn.model_selection import GridSearchCV, GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
warnings.filterwarnings("ignore", category=ConvergenceWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
DATA_DIR = "../data"
SONUC_DIR = "../sonuclar"
os.makedirs(SONUC_DIR, exist_ok=True)

# Modelde kullanılan stil özellikleri.
# Bilerek dışarıda bırakılanlar: oyuncu_elo, rakip_elo, elo_grubu4 (hedefle iç içe),
# oyun_id, oyuncu_id, sonuc, acilis_eco, zaman_kontrolu, renk.
OZELLIKLER = [
    "hamle_sayisi", "sah_orani", "alma_orani", "rok_yapti", "rok_hamlesi",
    "erken_vezir", "merkez_piyon_orani", "ort_hamle_suresi_sn", "sure_orani",
    "zaman_baskisi_orani", "gambit", "at_orani", "fil_orani", "kale_orani",
    "vezir_orani", "sah_hamle_orani", "piyon_orani", "terfi", "sure_std",
    "sure_medyan", "hizli_hamle", "ilk10_sure", "kalan_orani", "minkalan",
]
SINIFLAR = ["800-1199", "1200-1599", "1600-1999", "2000+"]

# Üç görev: hangi sütun tahmin ediliyor?
HEDEF = {
    "regresyon": "oyuncu_elo",     # Elo değerini tahmin et
    "dortlu": "elo_grubu4",        # 4 Elo grubundan birini tahmin et
    "ikili": "elo_1600_ustu",      # Elo >= 1600 mü?
}
OLCUT = {                          # GridSearch içinde kullanılan ölçüt
    "regresyon": "neg_mean_absolute_error",
    "dortlu": "f1_macro",
    "ikili": "roc_auc",
}


def veriyi_yukle(seviye="pencere"):
    """seviye="pencere": her satır bir oyuncunun 20 oyunluk özeti (ana tablo, 1820 satır)
    seviye="oyun":    her satır tek bir oyun (42 bin satır, daha gürültülü)"""
    dosya = "pencere_ozellikleri.csv" if seviye == "pencere" else "oyun_ozellikleri.csv"
    return pd.read_csv(os.path.join(DATA_DIR, dosya))


def pipeline_olustur(model):
    """Eksik değer doldurma -> ölçekleme -> model. Hepsi sadece train verisiyle öğrenilir."""
    return Pipeline([
        ("doldur", SimpleImputer(strategy="median")),   # rok_hamlesi eksikleri (rok yapmayanlar)
        ("olcek", StandardScaler()),
        ("model", model),
    ])


def _tahmin_metrikleri(gorev, y_gercek, tahmin, olasilik=None):
    if gorev == "regresyon":
        return {
            "MAE": float(mean_absolute_error(y_gercek, tahmin)),
            "RMSE": float(np.sqrt(mean_squared_error(y_gercek, tahmin))),
            "R2": float(r2_score(y_gercek, tahmin)),
        }
    sonuc = {
        "dogruluk": float(accuracy_score(y_gercek, tahmin)),
        "macro_F1": float(f1_score(y_gercek, tahmin, average="macro")),
    }
    if gorev == "ikili" and olasilik is not None:
        sonuc["ROC_AUC"] = float(roc_auc_score(y_gercek, olasilik))
    return sonuc


def esik_sec(y_gercek, olasilik):
    """Eşik değeri seçimi: F1'i en yüksek yapan eşik (ve Youden J eşiği) bulunur."""
    esikler = np.linspace(0.05, 0.95, 91)
    f1ler = [f1_score(y_gercek, (olasilik >= e).astype(int)) for e in esikler]
    en_iyi_f1 = float(esikler[int(np.argmax(f1ler))])
    fpr, tpr, e2 = roc_curve(y_gercek, olasilik)
    youden = float(e2[int(np.argmax(tpr - fpr))])
    return {"f1_esigi": en_iyi_f1, "youden_esigi": youden}


def capraz_degerlendir(ad, model, df, gorev, izgara=None, dis_kat=5, kaydet=True, seviye="pencere"):
    """Oyuncuya göre gruplanmış çapraz doğrulama.

    - Dış döngü: GroupKFold (aynı oyuncu hem train hem test'te olmaz)
    - İç döngü (izgara verilirse): GridSearchCV, sadece train oyuncuları içinde
    - Sonuçlar tüm test katlarının birleşik tahminleri üzerinden hesaplanır
    """
    X = df[OZELLIKLER]
    y = df[HEDEF[gorev]]
    g = df["oyuncu_id"]
    dis = GroupKFold(n_splits=dis_kat)

    tahmin = np.empty(len(df), dtype=object if gorev == "dortlu" else float)
    olasilik = np.full(len(df), np.nan)
    en_iyi = []
    t0 = time.time()

    for tr, te in dis.split(X, y, g):
        m = pipeline_olustur(model)
        if izgara:
            m = GridSearchCV(m, izgara, cv=GroupKFold(n_splits=3),
                             scoring=OLCUT[gorev], n_jobs=-1)
            m.fit(X.iloc[tr], y.iloc[tr], groups=g.iloc[tr])
            en_iyi.append({k.replace("model__", ""): (v if isinstance(v, (int, float, str)) else str(v))
                           for k, v in m.best_params_.items()})
        else:
            m.fit(X.iloc[tr], y.iloc[tr])
        tahmin[te] = m.predict(X.iloc[te])
        if gorev == "ikili":
            olasilik[te] = m.predict_proba(X.iloc[te])[:, 1]

    y_gercek = y.to_numpy()
    sonuc = {"ad": ad, "gorev": gorev, "seviye": seviye, "sure_sn": round(time.time() - t0, 1)}
    sonuc.update(_tahmin_metrikleri(gorev, y_gercek, tahmin,
                                    olasilik if gorev == "ikili" else None))
    if gorev == "ikili":
        sonuc["oof_olasilik"] = [round(float(p), 5) for p in olasilik]
        e = esik_sec(y_gercek, olasilik)
        sonuc.update(e)
        sec = (olasilik >= e["f1_esigi"]).astype(int)
        sonuc["dogruluk_f1_esigi"] = float(accuracy_score(y_gercek, sec))
        sonuc["F1_f1_esigi"] = float(f1_score(y_gercek, sec))
    if gorev == "dortlu":
        sonuc["karisiklik"] = confusion_matrix(y_gercek, tahmin, labels=SINIFLAR).tolist()
    if izgara:
        sonuc["en_iyi_parametreler"] = en_iyi
    if kaydet:
        with open(os.path.join(SONUC_DIR, f"{seviye}__{gorev}__{ad}.json"), "w", encoding="utf-8") as f:
            json.dump(sonuc, f, ensure_ascii=False, indent=2)
    return sonuc, tahmin, olasilik


def sonuclari_topla():
    """sonuclar/ klasöründeki tüm json dosyalarını tabloya çevirir."""
    satirlar = []
    for dosya in sorted(os.listdir(SONUC_DIR)):
        if dosya.endswith(".json"):
            with open(os.path.join(SONUC_DIR, dosya), encoding="utf-8") as f:
                satirlar.append(json.load(f))
    return pd.DataFrame(satirlar)


def ozet(sonuclar):
    """Bir ya da birkaç sonuç sözlüğünü okunaklı bir tabloya çevirir."""
    tablo = pd.DataFrame(sonuclar)
    istenen = ["ad", "gorev", "MAE", "RMSE", "R2", "dogruluk", "macro_F1", "ROC_AUC"]
    return tablo[[c for c in istenen if c in tablo.columns]].round(3)
