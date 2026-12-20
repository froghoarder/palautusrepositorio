from kps_peli import KPSPeli
from tekoaly_parannettu import TekoalyParannettu


class KPSParempiTekoaly(KPSPeli):
    def __init__(self):
        super().__init__()
        self._tekoaly = TekoalyParannettu(10)

    def _pyyda_tokan_siirto(self, ekan_siirto):
        return self._tekoaly.anna_siirto()

    def _nayta_tokan_siirto(self, siirto):
        print(f"Tietokone valitsi: {siirto}")

    def _aseta_ekan_siirto(self, siirto):
        self._tekoaly.aseta_siirto(siirto)
