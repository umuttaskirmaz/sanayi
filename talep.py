from kayit import Kayit

BEKLIYOR = "BEKLIYOR"
ONAYLANDI = "ONAYLANDI"
REDDEDILDI = "REDDEDILDI"
IADE_EDILDI = "IADE_EDILDI"


class Talep(Kayit):
    """Bir dükkânın başka bir dükkândan parça istemesi.
    Ödünç ve satış talepleri bu sınıftan türer; farkları iade edilip edilemedikleridir."""

    TUR = ""

    def __init__(self, parca_id, isteyen_usta_id, adet, aciklama="", durum=BEKLIYOR,
                 tarih="", id=None):
        super().__init__(id)
        self.parca_id = parca_id
        self.isteyen_usta_id = isteyen_usta_id
        self.adet = adet
        self.aciklama = aciklama or ""
        self._durum = durum
        self.tarih = tarih
        # Listelerde gösterilen bilgiler (veri tabanında JOIN ile gelir)
        self.parca_ad = ""
        self.parca_kod = ""
        self.veren_usta_id = None
        self.isteyen_dukkan = ""
        self.veren_dukkan = ""

    @property
    def tur(self):
        return self.TUR

    @property
    def adet(self):
        return self._adet

    @adet.setter
    def adet(self, deger):
        if int(deger) <= 0:
            raise ValueError("İstenen adet en az 1 olmalı.")
        self._adet = int(deger)

    @property
    def durum(self):
        return self._durum

    def onayla(self):
        if self._durum != BEKLIYOR:
            raise ValueError("Sadece bekleyen talepler onaylanabilir.")
        self._durum = ONAYLANDI

    def reddet(self):
        if self._durum != BEKLIYOR:
            raise ValueError("Sadece bekleyen talepler reddedilebilir.")
        self._durum = REDDEDILDI

    def iade_et(self):
        raise ValueError("Bu talep türünde iade yapılamaz.")

    def silinebilir_mi(self):
        return self._durum != ONAYLANDI

    def borc_olusturur_mu(self):
        """Onaylanınca isteyen dükkânın hesabına borç yazılır mı?"""
        return False

    @staticmethod
    def satirdan(satir):
        if satir["tur"] == OduncTalebi.TUR:
            talep = OduncTalebi(satir["parca_id"], satir["isteyen_usta_id"], satir["adet"],
                                satir["aciklama"], satir["durum"], satir["tarih"], satir["id"])
        else:
            talep = SatisTalebi(satir["parca_id"], satir["isteyen_usta_id"], satir["adet"],
                                satir["aciklama"], satir["durum"], satir["tarih"], satir["id"])
        talep.parca_ad = satir["parca_ad"]
        talep.parca_kod = satir["parca_kod"]
        talep.veren_usta_id = satir["veren_usta_id"]
        talep.isteyen_dukkan = satir["isteyen_dukkan"]
        talep.veren_dukkan = satir["veren_dukkan"]
        return talep


class OduncTalebi(Talep):
    """Ödünç alınan parça, onaylandıktan sonra sahibine iade edilir."""

    TUR = "ODUNC"

    def __init__(self, parca_id, isteyen_usta_id, adet, aciklama="", durum=BEKLIYOR,
                 tarih="", id=None):
        super().__init__(parca_id, isteyen_usta_id, adet, aciklama, durum, tarih, id)

    def iade_et(self):
        if self._durum != ONAYLANDI:
            raise ValueError("Sadece onaylanmış ödünç talepleri iade alınabilir.")
        self._durum = IADE_EDILDI


class SatisTalebi(Talep):
    """Satın alınan parça karşı dükkâna geçer, iade edilmez."""

    TUR = "SATIS"

    def __init__(self, parca_id, isteyen_usta_id, adet, aciklama="", durum=BEKLIYOR,
                 tarih="", id=None):
        super().__init__(parca_id, isteyen_usta_id, adet, aciklama, durum, tarih, id)

    def borc_olusturur_mu(self):
        return True

    def iade_et(self):
        raise ValueError("Satılan parça iade alınamaz; sadece ödünç talepleri iade edilir.")
