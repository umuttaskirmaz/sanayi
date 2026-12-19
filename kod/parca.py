from kayit import Kayit


class Parca(Kayit):
    """Bir dükkânın stoğundaki parça."""

    def __init__(self, usta_id, kod, ad, kategori, uyumlu_arac, adet, min_stok, fiyat, id=None):
        super().__init__(id)
        self.usta_id = usta_id
        self.kod = kod
        self.ad = ad
        self.kategori = kategori
        self.uyumlu_arac = uyumlu_arac or ""
        self.adet = adet
        self.min_stok = min_stok
        self.fiyat = fiyat
        # Arama sonuçlarında parçanın sahibi olan dükkânın bilgileri de gösterilir
        self.dukkan_adi = ""
        self.ad_soyad = ""
        self.telefon = ""

    @property
    def kod(self):
        return self._kod

    @kod.setter
    def kod(self, deger):
        self._kod = self.bos_olamaz(deger, "Parça kodu").upper()

    @property
    def ad(self):
        return self._ad

    @ad.setter
    def ad(self, deger):
        self._ad = self.bos_olamaz(deger, "Parça adı")

    @property
    def kategori(self):
        return self._kategori

    @kategori.setter
    def kategori(self, deger):
        self._kategori = self.bos_olamaz(deger, "Kategori")

    @property
    def adet(self):
        return self._adet

    @adet.setter
    def adet(self, deger):
        if int(deger) < 0:
            raise ValueError("Adet negatif olamaz.")
        self._adet = int(deger)

    @property
    def min_stok(self):
        return self._min_stok

    @min_stok.setter
    def min_stok(self, deger):
        if int(deger) < 0:
            raise ValueError("Kritik stok seviyesi negatif olamaz.")
        self._min_stok = int(deger)

    @property
    def fiyat(self):
        return self._fiyat

    @fiyat.setter
    def fiyat(self, deger):
        if float(deger) < 0:
            raise ValueError("Fiyat negatif olamaz.")
        self._fiyat = float(deger)

    def kritik_mi(self):
        return self.adet <= self.min_stok

    def toplam_deger(self):
        return self.adet * self.fiyat

    def stoktan_dus(self, miktar):
        if miktar > self.adet:
            raise ValueError(f"Stokta yeterli {self.ad} yok. Mevcut: {self.adet}, istenen: {miktar}.")
        self.adet = self.adet - miktar

    def stoga_ekle(self, miktar):
        self.adet = self.adet + miktar

    @classmethod
    def satirdan(cls, satir):
        parca = cls(satir["usta_id"], satir["kod"], satir["ad"], satir["kategori"],
                    satir["uyumlu_arac"], satir["adet"], satir["min_stok"], satir["fiyat"],
                    satir["id"])
        sutunlar = satir.keys()
        if "dukkan_adi" in sutunlar:
            parca.dukkan_adi = satir["dukkan_adi"]
            parca.ad_soyad = satir["ad_soyad"]
            parca.telefon = satir["telefon"]
        return parca

    def __str__(self):
        return f"{self.ad} ({self.kod})"
