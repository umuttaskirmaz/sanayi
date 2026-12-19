from kayit import Kayit

EN_UZUN_MESAJ = 500


class Mesaj(Kayit):
    """İki dükkân arasında gönderilen tek bir mesaj."""

    def __init__(self, gonderen_usta_id, alici_usta_id, metin, okundu=False, tarih="", id=None):
        super().__init__(id)
        if gonderen_usta_id == alici_usta_id:
            raise ValueError("Kendine mesaj gönderemezsin.")
        self.gonderen_usta_id = gonderen_usta_id
        self.alici_usta_id = alici_usta_id
        self.metin = metin
        self.okundu = bool(okundu)
        self.tarih = tarih

    @property
    def metin(self):
        return self._metin

    @metin.setter
    def metin(self, deger):
        metin = self.bos_olamaz(deger, "Mesaj")
        if len(metin) > EN_UZUN_MESAJ:
            raise ValueError(f"Mesaj en fazla {EN_UZUN_MESAJ} karakter olabilir.")
        self._metin = metin

    def benden_mi(self, usta_id):
        return self.gonderen_usta_id == usta_id

    def karsi_taraf(self, usta_id):
        if self.gonderen_usta_id == usta_id:
            return self.alici_usta_id
        return self.gonderen_usta_id

    @classmethod
    def satirdan(cls, satir):
        return cls(satir["gonderen_usta_id"], satir["alici_usta_id"], satir["metin"],
                   satir["okundu"], satir["tarih"], satir["id"])


class Konusma:
    """Bir ustanın başka bir dükkânla olan mesajlaşmasının özeti (mesaj listesi ekranı için)."""

    def __init__(self, diger_usta):
        self.diger_usta = diger_usta
        self.son_mesaj = None
        self.okunmamis = 0

    @property
    def id(self):
        return self.diger_usta.id

    @property
    def dukkan_adi(self):
        return self.diger_usta.dukkan_adi

    def mesaj_ekle(self, mesaj, benim_id):
        if self.son_mesaj is None:
            self.son_mesaj = mesaj
        if not mesaj.benden_mi(benim_id) and not mesaj.okundu:
            self.okunmamis += 1
