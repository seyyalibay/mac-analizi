
# genel olarak anladığım kadarıyla bu kısım benim yazdığım seylerin sadece kodları acan
# kisilerin degil github linki(sitelive alma kısmı)tıklayanlarında görmesine yarıyor
# bazı seyleri sayfa duzgun gozuksun diye aidan eklemesini istedim diger turlu yapınca
# cok karisik gozukuyordu sizin ornek odevinizin duzeninde gozukebilmesi icin
# neler yapmam gerektigini o sekilde bulup eklettim (st divider st tabs plt close) vs
# bu ve bu tarz seyleri
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Milli Maçlarda Ev Avantajı", layout="wide")


def turkce_sira(ad):
    """Ç, İ, Ö, Ş, Ü harflerini Türkçe alfabedeki yerine koyar."""
    harfler = {"Ç": "Cz", "İ": "Iz", "Ö": "Oz", "Ş": "Sz", "Ü": "Uz"}
    for harf, yeri in harfler.items():
        ad = ad.replace(harf, yeri)
    return ad


def donem_ozeti(ad, maclar, ev, dep):
    """Bir dönemin özet sayılarını sözlük olarak döndürür."""
    ev_orani = ev["ev_kazandi"].mean() * 100
    dep_orani = dep["dep_kazandi"].mean() * 100
    return {
        "Dönem": ad,
        "Maç sayısı": len(maclar),
        "Maç başına gol": maclar["toplam_gol"].mean(),
        "Evde kazanma (%)": ev_orani,
        "Depte kazanma (%)": dep_orani,
        "Fark (puan)": ev_orani - dep_orani
    }


#verinin okundugu kisim
maclar = pd.read_csv("maclar.csv")
maclar["turnuva"] = [t.replace("é", "e") for t in maclar["turnuva"]]
maclar["mac_turu"] = [t.replace("é", "e") for t in maclar["mac_turu"]]
maclar["ev_kazandi"] = maclar["sonuc"] == "Ev"
maclar["dep_kazandi"] = maclar["sonuc"] == "Dep"

st.title("Milli Maçlarda Ev Avantajı")
st.caption("ana sorumuz evde oynamak gercekten avantajlı mı ona bakiyoruz")

# FİLTRELER
st.sidebar.header("Filtreler")
ilk_yil = int(maclar["yil"].min())
son_yil = int(maclar["yil"].max())
# iki uclu kaydirma cubugu baslangic ve bitis yili birlikte seciliyor bu kisimda da aidan yardim aldim sizin ornek
# olarak attiginiz projede tek ucluydu ben donem aralik icin ayri ayri bakilabilmesini istedigim icin boyle yaptim
bas, son = st.sidebar.slider("Hangi yıllar arası", ilk_yil, son_yil, (ilk_yil, son_yil), step=1)
tum_takimlar = set(maclar["ev"]) | set(maclar["dep"])
takim_listesi = sorted(tum_takimlar, key=lambda ad: turkce_sira(ad))
takim = st.sidebar.selectbox("Takım", ["Tümü"] + takim_listesi)

donem = maclar[(maclar["yil"] >= bas) & (maclar["yil"] < son + 1)]
secilen = donem
if takim != "Tümü":
    secilen = donem[(donem["ev"] == takim) | (donem["dep"] == takim)]

# secilen takimin oynadigi turnuvalar kutucuk olarak cikiyor
tur_sirasi = [
    "Dünya Kupası", "Dünya Kupası elemesi", "EURO", "EURO elemesi", "Uluslar Ligi",
    "Afrika Kupası", "Afrika Kupası elemesi", "Asya Kupası", "Asya Kupası elemesi",
    "Copa America", "Hazırlık maçı", "Diğer turnuvalar"
]
oynanan_turler = set(secilen["mac_turu"])
turler = [t for t in tur_sirasi if t in oynanan_turler]
st.sidebar.caption("Maç türü birden fazla secilebilir")
# burada birden fazla turnuva secilebilsin istedigim icin selectbox kullanmadım
# selectbox kullanınca sadece bir tane secilebiliyormus bu yuzden bu kısımda
# kutucuklar(st checkbox) komutunu kullanarak yazmamis gerekiyormus yine aidan yardim aldim
secilen_turler = [t for t in turler if st.sidebar.checkbox(t, value=True)]

donem = donem[np.array([t in secilen_turler for t in donem["mac_turu"]], dtype=np.bool_)]
secilen = secilen[np.array([t in secilen_turler for t in secilen["mac_turu"]], dtype=np.bool_)]
sahali = donem[donem["saha"] == "Ev"]          # tarafsız sahadaki maclar haric

if takim == "Tümü":
    ev = sahali
    dep = sahali
else:
    ev = sahali[sahali["ev"] == takim]
    dep = sahali[sahali["dep"] == takim]

if len(ev) == 0 or len(dep) == 0:
    st.warning("bu secimde karşılastıracak ev ve dep maçı cıkmadı baska maç türleri de secmen lazım")
    st.stop()

# ozetler
ev_orani = ev["ev_kazandi"].mean() * 100
dep_orani = dep["dep_kazandi"].mean() * 100
fark = ev_orani - dep_orani

k1, k2, k3, k4 = st.columns(4)
k1.metric("Toplam maç", f"{len(secilen):,}".replace(",", "."))
k2.metric("Maç başına gol", f"{secilen['toplam_gol'].mean():.2f}")
k3.metric("Evde kazanma", f"%{ev_orani:.1f}")
k4.metric("Depte kazanma", f"%{dep_orani:.1f}")
st.caption("kazanma oranlarında tarafsiz sahada oynanan maclar yok onları hariç tuttum")

sek1, sek2, sek3, sek4, sek5 = st.tabs(
    ["Ev ve dep", "Yıllara göre", "Dönem karşılaştırma", "Dağılımlar", "Takımlar ve tablo"]
)

# ev ve dep
with sek1:
    sol, sag = st.columns(2)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(["Ev", "Dep"], [ev_orani, dep_orani], color=["#1B4181", "#FFB800"])
    ax.set_title("Ev ve Dep Kazanma Oranı")
    ax.set_ylabel("Kazanılan maç (%)")
    ax.set_ylim(0, 100)
    berabere = len(ev[ev["sonuc"] == "Beraberlik"]) / len(ev) * 100
    with sol:
        st.pyplot(fig)
        plt.close(fig)
        st.caption(f"evde oynanan maçların %{ev_orani:.1f} kadarı kazanılmıs %{berabere:.1f} kadarı berabere bitmis")

    # macta atilan ortalama gol
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(["Ev", "Dep"], [ev["ev_gol"].mean(), dep["dep_gol"].mean()],
           color=["#1B4181", "#FFB800"])
    ax.set_title("Maç Başına Attığı Gol")
    ax.set_ylabel("Ortalama gol")
    with sag:
        st.pyplot(fig)
        plt.close(fig)
        st.caption(f"evde maç basına {ev['ev_gol'].mean():.2f} gol atılırken depte {dep['dep_gol'].mean():.2f} gol atılmıs")

    # mac turune gore avantaj 30 mactan az olan turler yaniltmasin diye alinmiyor
    tur_adlari = []
    tur_farklari = []
    for t in secilen_turler:
        ev_tur = ev[ev["mac_turu"] == t]
        dep_tur = dep[dep["mac_turu"] == t]
        if len(ev_tur) >= 30 and len(dep_tur) >= 30:
            tur_adlari.append(t)
            tur_farklari.append((ev_tur["ev_kazandi"].mean() - dep_tur["dep_kazandi"].mean()) * 100)
    sol, sag = st.columns(2)
    with sol:
        if len(tur_adlari) > 0:
            fig, ax = plt.subplots(figsize=(6.5, 4))
            ax.bar(tur_adlari, tur_farklari, color="#1B4181")
            ax.set_title("Maç Türüne Göre Ev Avantajı")
            ax.set_ylabel("Ev - dep farkı (puan)")
            ax.tick_params(axis="x", rotation=90)
            st.pyplot(fig)
            plt.close(fig)
            if len(tur_adlari) > 1:
                en_yuksek = tur_adlari[tur_farklari.index(max(tur_farklari))]
                st.caption(f"ev avantajının en yuksek cıktıgı tür {en_yuksek}")
                st.caption("Dünya Kupası ve Copa America gibi turnuvalarda evde oynayan genelde turnuvayı düzenleyen ülke")
                st.caption("o yüzden bu türlerde fark daha fazla cıkabiliyor")
            st.caption("en az 30 ev ve 30 dep maçı olan turleri aldım azı yaniltabilir")
        else:
            st.caption("bu secimde en az 30 ev ve 30 dep maçı olan tur yok")

    if fark > 0:
        st.caption(f"evde kazanma oranı depten {fark:.1f} puan daha yuksek çıktı")
    else:
        st.caption("bu secimde ev avantajı diye bir sey görünmüyor")
    if len(ev) < 30 or len(dep) < 30:
        st.caption("dikkat maç sayısı az oldugu icin bu oranlar bizi yanıltabilir")

# yılyıl baktıgimiz kısım
# secilen aralik kisaysa (20 yil ve alti) tek tek yillara uzunsa on yillara bakiyoruz
if son - bas < 20:
    zaman = "yil"
    zaman_adi = "Yıl"
    zaman_eki = "yılında"
    baslik = "Yıllara Göre"
else:
    zaman = "on_yil"
    zaman_adi = "On yıl (1980 = 1980-1989)"
    zaman_eki = "doneminde"
    baslik = "On Yıllara Göre"

yillik = secilen.groupby(zaman).agg(
    mac_sayisi=("toplam_gol", "count"),
    ort_gol=("toplam_gol", "mean")
)
yillik["ev_orani"] = ev.groupby(zaman)["ev_kazandi"].mean() * 100
yillik["dep_orani"] = dep.groupby(zaman)["dep_kazandi"].mean() * 100
yillik["ev_gol"] = ev.groupby(zaman)["ev_gol"].mean()
yillik["dep_gol"] = dep.groupby(zaman)["dep_gol"].mean()
yillar = [str(y) for y in yillik.index]

with sek2:
    sol, sag = st.columns(2)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(yillar, yillik["ev_orani"], marker="o", color="#1B4181", linewidth=2,
            label="Ev")
    ax.plot(yillar, yillik["dep_orani"], marker="s", color="#FFB800", linewidth=2,
            label="Dep")
    ax.set_title(f"{baslik} Kazanma Oranı")
    ax.set_xlabel(zaman_adi)
    ax.set_ylabel("Kazanılan maç (%)")
    ax.set_ylim(0, 105)
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)
    with sol:
        st.pyplot(fig)
        plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(yillar, yillik["ev_gol"], marker="o", color="#1B4181", linewidth=2,
            label="Ev")
    ax.plot(yillar, yillik["dep_gol"], marker="s", color="#FFB800", linewidth=2,
            label="Dep")
    ax.set_title(f"{baslik} Attığı Gol")
    ax.set_xlabel(zaman_adi)
    ax.set_ylabel("Ortalama gol")
    ax.tick_params(axis="x", rotation=45)
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.4)
    with sag:
        st.pyplot(fig)
        plt.close(fig)
        if len(yillik[yillik["ort_gol"] == yillik["ort_gol"].max()]) == 1:
            st.caption(f"maç basına en cok gol {yillar[np.argmax(yillik['ort_gol'])]} {zaman_eki} atılmıs ortalama {yillik['ort_gol'].max():.2f}")
            st.caption(f"o donemde oynanan maç sayısı {yillik['mac_sayisi'].values[np.argmax(yillik['ort_gol'])]} az ise cok guvenmemek lazım")

    # mac sayisi
    sol, sag = st.columns(2)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(yillar, yillik["mac_sayisi"], color="#1B4181")
    ax.set_title(f"{baslik} Maç Sayısı")
    ax.set_xlabel(zaman_adi)
    ax.set_ylabel("Maç sayısı")
    ax.tick_params(axis="x", rotation=45)
    with sol:
        st.pyplot(fig)
        plt.close(fig)
        if len(yillik[yillik["mac_sayisi"] == yillik["mac_sayisi"].max()]) == 1:
            st.caption(f"en cok maç {yillar[np.argmax(yillik['mac_sayisi'])]} {zaman_eki} oynanmıs")
        if zaman == "on_yil" and son == son_yil:
            st.caption("2020 donemi daha bitmedigi icin oradaki sayı eksik")

    st.caption("ilk grafikte iki cizginin arası ne kadar acıksa ev avantajı o kadar fazla")
    st.caption("not az mac oynanan yıllarda çizgiler cok inip cıkabiliyor")

# secilen yil araligini kendi icinde karsilastirma
with sek3:
    if bas == son:
        st.caption("karsılastırma için en az iki yıl secmen lazım")
    else:
        # araligi ortadan ikiye boluyoruz ilk yari ve ikinci yari
        orta = (bas + son) // 2
        ozetler = [
            donem_ozeti(f"{bas}-{orta}", secilen[secilen["yil"] < orta + 1],
                        ev[ev["yil"] < orta + 1], dep[dep["yil"] < orta + 1]),
            donem_ozeti(f"{orta + 1}-{son}", secilen[secilen["yil"] > orta],
                        ev[ev["yil"] > orta], dep[dep["yil"] > orta])
        ]
        karsilastirma = pd.DataFrame(ozetler)
        karsilastirma = karsilastirma.set_index("Dönem")
        st.caption(f"sectigin {bas}-{son} arasını ortadan ikiye bölüp karsılastırıyoruz")
        st.dataframe(karsilastirma.round(2))

        donemler = karsilastirma.index
        sol, sag = st.columns(2)
        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.bar(donemler, karsilastirma["Fark (puan)"], color=["#8FADE0", "#1B4181"])
        ax.set_title("İki Dönemde Ev Avantajı")
        ax.set_ylabel("Ev - dep farkı (puan)")
        with sol:
            st.pyplot(fig)
            plt.close(fig)

        degisim = ozetler[1]["Fark (puan)"] - ozetler[0]["Fark (puan)"]
        if degisim > 0:
            st.caption(f"ev avantajı ikinci donemde {degisim:.1f} puan artmıs")
        elif degisim < 0:
            st.caption(f"ev avantajı ikinci donemde {np.abs(degisim):.1f} puan azalmıs")
        else:
            st.caption("bu secimde iki dönem arasında fark hesaplanamadi")
        gol_1 = ozetler[0]["Maç başına gol"]
        gol_2 = ozetler[1]["Maç başına gol"]
        if gol_1 > 0 and gol_2 > 0:
            st.caption(f"maç basına gol ilk dönemde {gol_1:.2f} iken ikinci donemde {gol_2:.2f} olmus")

    yillik["fark"] = yillik["ev_orani"] - yillik["dep_orani"]
    tablo = yillik.rename(columns={
        "mac_sayisi": "Maç sayısı", "ort_gol": "Maç başına gol",
        "ev_orani": "Evde kazanma (%)", "dep_orani": "Depte kazanma (%)",
        "ev_gol": "Evde attığı gol", "dep_gol": "Depte attığı gol",
        "fark": "Fark (puan)"
    })
    st.caption(f"{baslik} tablo")
    st.dataframe(tablo.round(2))

# dagilimlar
with sek4:
    sol, sag = st.columns(2)

    goller = secilen["toplam_gol"].clip(upper=12)
    aralik = goller.max() - goller.min() + 1          # her gol sayısına bir cubuk
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.hist(goller, bins=aralik, color="#1B4181", edgecolor="white")
    ax.set_title("Toplam Gol Dağılımı (12 = 12 ve üzeri)")
    ax.set_xlabel("Maçtaki toplam gol")
    ax.set_ylabel("Maç sayısı")
    with sol:
        st.pyplot(fig)
        plt.close(fig)
        gol_sayilari = secilen["toplam_gol"].value_counts()
        if len(gol_sayilari[gol_sayilari == gol_sayilari.max()]) == 1:
            st.caption(f"en cok {gol_sayilari.index[0]} gollü maçlar oynanmıs")

    farklar = secilen["gol_farki"].clip(upper=8)
    aralik = farklar.max() - farklar.min() + 1
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.hist(farklar, bins=aralik, color="#FFB800", edgecolor="white")
    ax.set_title("Gol Farkı Dağılımı (8 = 8 ve üzeri)")
    ax.set_xlabel("Gol farkı (0 = beraberlik)")
    ax.set_ylabel("Maç sayısı")
    with sag:
        st.pyplot(fig)
        plt.close(fig)
        yakin = len(secilen[secilen["gol_farki"] < 2]) / len(secilen) * 100
        st.caption(f"maçların %{yakin:.1f} kadarı berabere ya da tek farkla bitmis")

    sol, sag = st.columns(2)
    tur_sayilari = secilen["mac_turu"].value_counts()
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(tur_sayilari.index, tur_sayilari.values, color="#1B4181")
    ax.set_title("Maç Türlerine Göre Maç Sayısı")
    ax.set_ylabel("Maç sayısı")
    ax.tick_params(axis="x", rotation=90)
    with sol:
        st.pyplot(fig)
        plt.close(fig)
        if len(tur_sayilari[tur_sayilari == tur_sayilari.max()]) == 1:
            st.caption(f"en cok oynanan maç türü {tur_sayilari.index[0]}")

# milli takımlar ve tavlo
with sek5:
    sol, sag = st.columns(2)

    takimlar = sahali.groupby("ev").agg(
        ev_mac=("ev_kazandi", "count"),
        ev_orani=("ev_kazandi", "mean")
    )
    dep_ozet = sahali.groupby("dep").agg(
        dep_mac=("dep_kazandi", "count"),
        dep_orani=("dep_kazandi", "mean")
    )
    takimlar["dep_mac"] = dep_ozet["dep_mac"]
    takimlar["dep_orani"] = dep_ozet["dep_orani"]
    takimlar = takimlar[(takimlar["ev_mac"] >= 100) & (takimlar["dep_mac"] >= 100)].copy()
    takimlar["fark"] = (takimlar["ev_orani"] - takimlar["dep_orani"]) * 100
    ilk_10 = takimlar.sort_values("fark", ascending=False).head(10)

    if len(ilk_10) > 0:
        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.bar(ilk_10.index, ilk_10["fark"], color="#1B4181")
        ax.set_title("Evde En Çok Güçlenen Takımlar")
        ax.set_ylabel("Ev - dep farkı (puan)")
        ax.tick_params(axis="x", rotation=45)
        with sol:
            st.pyplot(fig)
            plt.close(fig)
            st.caption(f"evde en cok guclenen takım {ilk_10.index[0]} fark {ilk_10['fark'].max():.1f} puan")
            st.caption("en az 100 ev ve 100 dep maçı olanlari aldım sadece secili maç turleri sayılıyor")
    else:
        with sol:
            st.caption("bu secimde en az 100 ev ve 100 dep maçı olan takim yok")

    if len(takimlar) > 0:
        fig, ax = plt.subplots(figsize=(6.5, 4))
        ax.scatter(takimlar["ev_orani"] * 100, takimlar["dep_orani"] * 100, color="#1B4181",
                   alpha=0.7, edgecolor="white", label="Takımlar")
        secili = takimlar[takimlar.index == takim]
        if len(secili) > 0:
            ax.scatter(secili["ev_orani"] * 100, secili["dep_orani"] * 100, color="#FFB800",
                       edgecolor="white", label=takim)
        ax.set_title("Takımların Ev ve Dep Kazanma Oranları")
        ax.set_xlabel("Evde kazanma (%)")
        ax.set_ylabel("Depte kazanma (%)")
        ax.legend(loc="upper left")
        with sag:
            st.pyplot(fig)
            plt.close(fig)
            evde_iyi = len(takimlar[takimlar["fark"] > 0])
            st.caption(f"buradaki {len(takimlar)} takımdan {evde_iyi} tanesi evde depten daha fazla kazanmıs")
            st.caption("her nokta bir takım ve takım secersen sari nokta o takım oluyor")

    st.caption("en farkli biten 20 maç")
    en_farkli = secilen.sort_values("gol_farki", ascending=False).head(20)
    st.dataframe(en_farkli[["tarih", "ev", "ev_gol", "dep_gol", "dep", "mac_turu"]])


# tum maclarla hesaplanan sonuc kismi
tum_sahali = maclar[maclar["saha"] == "Ev"]
ev_tum = tum_sahali["ev_kazandi"].mean() * 100
dep_tum = tum_sahali["dep_kazandi"].mean() * 100
maclar_1950 = maclar[maclar["on_yil"] == 1950]
maclar_2020 = maclar[maclar["on_yil"] == 2020]
gol_1950 = maclar_1950["toplam_gol"].mean()
gol_2020 = maclar_2020["toplam_gol"].mean()

st.divider()
st.title("Sonuç")
st.caption(f"butun maçlara bakınca evde kazanma oranı %{ev_tum:.1f} depte ise %{dep_tum:.1f} cıktı yani evde oynamak avantajlı")
st.caption("bu avantajın sebebi seyirci ya da yol yorgunlugu olabilir ama bu veriyle onu ölcemiyoruz")
st.caption(f"maç basına gol 1950lerde {gol_1950:.1f} iken 2020lerde {gol_2020:.1f} olmuş")
st.caption("takımların gucunu hesaba katmadım o yüzden farkın hepsi sahadan olmayabilir")
st.caption("ders odevi için yapıldı veriyi kaggledan aldım martj42 International football results CC0")
