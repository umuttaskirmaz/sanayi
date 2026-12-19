from kayit import Kayit


class HesapHareketi(Kayit):
    """İki dükkân arasındaki cari hesapta tek bir satır.
    Borç ve ödeme bu sınıftan türer; bakiyeye etkileri ters yöndedir."""

    TUR = ""
    ISARET = 0  # BorcKaydi +1, OdemeKaydi -1

    def __init__(self, alacakli_usta_id, borclu_usta_id, tutar, aciklama="", talep_id=None,
                 tarih="", id=None):
        super().__init__(id)
        if alacakli_usta_id == borclu_usta_id:
            raise ValueError("Bir dükkân kendisiyle hesap tutamaz.")
        self.alacakli_usta_id = alacakli_usta_id
        self.borclu_usta_id = borclu_usta_id
        self.tutar = tutar
        self.aciklama = aciklama or ""
        self.talep_id = talep_id
        self.tarih = tarih
        self.alacakli_dukkan = ""
        self.borclu_dukkan = ""

    @property
    def tur(self):
        return self.TUR

    @property
    def tutar(self):
        return self._tutar

    @tutar.setter
    def tutar(self, deger):
        if float(deger) <= 0:
            raise ValueError("Tutar sıfırdan büyük olmalı.")
        self._tutar = round(float(deger), 2)

    def ilgili_mi(self, usta_id):
        return usta_id in (self.alacakli_usta_id, self.borclu_usta_id)

    def karsi_taraf(self, usta_id):
        if self.alacakli_usta_id == usta_id:
            return self.borclu_usta_id
        return self.alacakli_usta_id

    def etkisi(self, usta_id):
        """Bu hareket, verilen ustanın alacağını ne kadar değiştirir? (+ alacak artar, - azalır)"""
        if self.alacakli_usta_id == usta_id:
            return self.ISARET * self.tutar
        return -self.ISARET * self.tutar

    def otomatik_mi(self):
        """Satış onayından gelen kayıtlar elle değiştirilemez."""
        return self.talep_id is not None

    @staticmethod
    def satirdan(satir):
        if satir["tur"] == OdemeKaydi.TUR:
            sinif = OdemeKaydi
        else:
            sinif = BorcKaydi
        hareket = sinif(satir["alacakli_usta_id"], satir["borclu_usta_id"], satir["tutar"],
                        satir["aciklama"], satir["talep_id"], satir["tarih"], satir["id"])
        if "alacakli_dukkan" in satir.keys():
            hareket.alacakli_dukkan = satir["alacakli_dukkan"]
            hareket.borclu_dukkan = satir["borclu_dukkan"]
        return hareket


class BorcKaydi(HesapHareketi):
    """Borçlu dükkân, alacaklı dükkâna borçlandı (örn. parça aldı)."""

    TUR = "BORC"
    ISARET = 1

    def __init__(self, alacakli_usta_id, borclu_usta_id, tutar, aciklama="", talep_id=None,
                 tarih="", id=None):
        super().__init__(alacakli_usta_id, borclu_usta_id, tutar, aciklama, talep_id, tarih, id)


class OdemeKaydi(HesapHareketi):
    """Borçlu dükkân, alacaklı dükkâna ödeme yaptı."""

    TUR = "ODEME"
    ISARET = -1

    def __init__(self, alacakli_usta_id, borclu_usta_id, tutar, aciklama="", talep_id=None,
                 tarih="", id=None):
        super().__init__(alacakli_usta_id, borclu_usta_id, tutar, aciklama, talep_id, tarih, id)


class CariHesap:
    """Bir dükkânın başka bir dükkânla olan hesabı: hareketler ve bakiye."""

    def __init__(self, benim_id, diger_usta):
        self.benim_id = benim_id
        self.diger_usta = diger_usta
        self.hareketler = []

    @property
    def id(self):
        return self.diger_usta.id

    @property
    def dukkan_adi(self):
        return self.diger_usta.dukkan_adi

    def hareket_ekle(self, hareket):
        if not hareket.ilgili_mi(self.benim_id):
            raise ValueError("Bu hareket bu hesaba ait değil.")
        self.hareketler.append(hareket)

    @property
    def bakiye(self):
        """+ ise karşı taraf bana borçlu, - ise ben ona borçluyum."""
        toplam = 0
        for hareket in self.hareketler:
            toplam += hareket.etkisi(self.benim_id)
        return round(toplam, 2)

    def durum(self):
        if self.bakiye > 0:
            return "Alacaklısın"
        if self.bakiye < 0:
            return "Borçlusun"
        return "Hesap kapalı"
