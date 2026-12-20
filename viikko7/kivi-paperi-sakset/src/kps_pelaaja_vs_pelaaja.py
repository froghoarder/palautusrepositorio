from kps_peli import KPSPeli


class KPSPelaajaVsPelaaja(KPSPeli):
    def _pyyda_tokan_siirto(self, ekan_siirto):
        return input("Toisen pelaajan siirto: ")
