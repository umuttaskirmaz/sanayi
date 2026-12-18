class Kayit:
    """Veri tabanından gelen her nesnenin ebeveyn sınıfı.
    Ortak olan şey: her kaydın bir id'si vardır ve metin alanları boş olamaz."""

    def __init__(self, id=None):
        self.id = id

    @staticmethod
    def bos_olamaz(deger, alan_adi):
        metin = str(deger).strip() if deger is not None else ""
        if metin == "":
            raise ValueError(f"{alan_adi} boş bırakılamaz.")
        return metin
