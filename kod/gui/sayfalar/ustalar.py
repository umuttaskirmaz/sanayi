"""Ustalar: sanayideki dükkânlar için ekle / listele / güncelle / sil."""
from tkinter import ttk, messagebox

from gui.yardimci import Tablo, al, guvenli, onayla, kart, dugme_satiri
from gui.formlar import form_ac, USTA_ALANLARI
from gui.sayfalar.temel import Sayfa


class UstalarSayfasi(Sayfa):
    BASLIK = "Ustalar"
    ALT_BASLIK = "Sanayi Ağı'ndaki tüm dükkânlar"

    def kur(self):
        ttk.Button(self.ust_sag, text="+ Dükkân ekle", style="Vurgu.TButton",
                   command=self._ekle, cursor="hand2").pack(side="right")
        dis, ic = kart(self.govde, fill="both", expand=True)
        self.tablo = Tablo(ic, [
            ("dukkan", "Dükkân", 200, "w"), ("usta", "Usta", 170, "w"),
            ("uzmanlik", "Uzmanlık", 140, "w"), ("telefon", "Telefon", 130, "w"),
            ("adres", "Konum", 150, "w"),
        ], yukseklik=15)
        self.tablo.pack(fill="both", expand=True, padx=16, pady=(14, 0))
        self.tablo.cift_tik(self._duzenle)
        dugme_satiri(ic, [("Düzenle", self._duzenle, "Ikincil.TButton"),
                          ("Sil", self._sil, "Tehlike.TButton")]
                     ).pack(anchor="w", padx=16, pady=14)

    def yenile(self):
        _, ustalar = guvenli(self, self.servis.usta_listele)
        self.tablo.doldur(ustalar, lambda u: (
            al(u, "dukkan_adi"), al(u, "ad_soyad"), al(u, "uzmanlik"),
            al(u, "telefon"), al(u, "adres")),
            etiket=lambda u: "benim" if al(u, "id") == self.usta_id else None)

    def _ekle(self):
        veri = form_ac(self, "Yeni dükkân", USTA_ALANLARI)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.usta_ekle, **veri)
        if basarili:
            self.yenile()
            self.bildir(f"{veri['dukkan_adi']} eklendi.")

    def _duzenle(self):
        usta = self.tablo.secili()
        if usta is None:
            messagebox.showinfo("Dükkân seçilmedi", "Düzenlemek için bir dükkân seçin.", parent=self)
            return
        veri = form_ac(self, "Dükkânı düzenle", USTA_ALANLARI, baslangic=usta)
        if veri is None:
            return
        basarili, _ = guvenli(self, self.servis.usta_guncelle, usta_id=al(usta, "id"), **veri)
        if not basarili:
            return
        if al(usta, "id") == self.usta_id:
            self.ana.usta_bilgisini_tazele()  # sol menüdeki bilgi değişti; ekran yeniden kurulur
            return
        self.yenile()
        self.bildir(f"{veri['dukkan_adi']} güncellendi.")

    def _sil(self):
        usta = self.tablo.secili()
        if usta is None:
            messagebox.showinfo("Dükkân seçilmedi", "Silmek için bir dükkân seçin.", parent=self)
            return
        kendisi = al(usta, "id") == self.usta_id
        uyari = ("Bu SENİN dükkânın. Silersen giriş ekranına dönersin.\n\n" if kendisi else "")
        if not onayla(self, "Dükkânı sil",
                      f"{uyari}“{al(usta, 'dukkan_adi')}” ve tüm parçaları, talepleri, "
                      f"ilanları silinsin mi?"):
            return
        basarili, _ = guvenli(self, self.servis.usta_sil, usta_id=al(usta, "id"))
        if not basarili:
            return
        if kendisi:
            self.ana.uyg.giris_goster()
            return
        self.yenile()
        self.bildir("Dükkân silindi.")
