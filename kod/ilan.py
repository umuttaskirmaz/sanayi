from kayit import Kayit


class Ilan(Kayit):
    """Arananlar panosuna yazılan, sanayide bulunamayan parça ilanı."""

    def __init__(self, usta_id, aranan, aciklama="", tarih="", id=None):
        super().__init__(id)
        self.usta_id = usta_id
        self.aranan = aranan
        self.aciklama = aciklama or ""
        self.tarih = tarih
        self.dukkan_adi = ""
        self.telefon = ""

    @property
    def aranan(self):
        return self._aranan

    @aranan.setter
    def aranan(self, deger):
        self._aranan = self.bos_olamaz(deger, "Aranan parça")

    def sahibi_mi(self, usta_id):
        return self.usta_id == usta_id

    @classmethod
    def satirdan(cls, satir):
        ilan = cls(satir["usta_id"], satir["aranan"], satir["aciklama"], satir["tarih"], satir["id"])
        if "dukkan_adi" in satir.keys():
            ilan.dukkan_adi = satir["dukkan_adi"]
            ilan.telefon = satir["telefon"]
        return ilan
