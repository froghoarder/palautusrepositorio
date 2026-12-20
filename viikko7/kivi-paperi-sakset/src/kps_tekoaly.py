from kps_peli import KPSPeli
from tekoaly import Tekoaly


class KPSTekoaly(KPSPeli):
    def __init__(self):
        super().__init__()
        self._tekoaly = Tekoaly()

    def _pyyda_tokan_siirto(self, ekan_siirto):
        return self._tekoaly.anna_siirto()

    def _nayta_tokan_siirto(self, siirto):
        print(f"Tietokone valitsi: {siirto}")
