from kayit import Kayit


class Usta(Kayit):
    """Sanayideki bir dükkân ve sahibi olan usta."""

    def __init__(self, ad_soyad, dukkan_adi, uzmanlik, telefon, adres="", id=None):
        super().__init__(id)
        self.ad_soyad = ad_soyad
        self.dukkan_adi = dukkan_adi
        self.uzmanlik = uzmanlik
        self.telefon = telefon
        self.adres = adres or ""

    @property
    def ad_soyad(self):
        return self._ad_soyad

    @ad_soyad.setter
    def ad_soyad(self, deger):
        self._ad_soyad = self.bos_olamaz(deger, "Usta adı soyadı")

    @property
    def dukkan_adi(self):
        return self._dukkan_adi

    @dukkan_adi.setter
    def dukkan_adi(self, deger):
        self._dukkan_adi = self.bos_olamaz(deger, "Dükkân adı")

    @property
    def uzmanlik(self):
        return self._uzmanlik

    @uzmanlik.setter
    def uzmanlik(self, deger):
        self._uzmanlik = self.bos_olamaz(deger, "Uzmanlık")

    @property
    def telefon(self):
        return self._telefon

    @telefon.setter
    def telefon(self, deger):
        metin = self.bos_olamaz(deger, "Telefon")
        rakamlar = ""
        for karakter in metin:
            if karakter.isdigit():
                rakamlar += karakter
            elif karakter not in " -()+":
                raise ValueError("Telefon numarasında sadece rakam olmalı.")
        if len(rakamlar) < 10 or len(rakamlar) > 12:
            raise ValueError("Telefon numarası 10 veya 11 haneli olmalı (örn. 0532 111 22 33).")
        self._telefon = metin

    @classmethod
    def satirdan(cls, satir):
        return cls(satir["ad_soyad"], satir["dukkan_adi"], satir["uzmanlik"],
                   satir["telefon"], satir["adres"], satir["id"])

    def __str__(self):
        return f"{self.dukkan_adi} ({self.ad_soyad})"
