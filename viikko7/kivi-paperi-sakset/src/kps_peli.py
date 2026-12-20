from abc import ABC, abstractmethod

from tuomari import Tuomari


class KPSPeli(ABC):
    def pelaa(self):
        tuomari = Tuomari()

        ekan_siirto = self._pyyda_ekan_siirto()
        tokan_siirto = self._pyyda_tokan_siirto(ekan_siirto)
        self._nayta_tokan_siirto(tokan_siirto)

        while self._onko_ok_siirto(ekan_siirto) and self._onko_ok_siirto(tokan_siirto):
            tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)
            print(tuomari)

            ekan_siirto = self._pyyda_ekan_siirto()
            tokan_siirto = self._pyyda_tokan_siirto(ekan_siirto)
            self._nayta_tokan_siirto(tokan_siirto)
            self._aseta_ekan_siirto(ekan_siirto)

        print("Kiitos!")
        print(tuomari)

    def _pyyda_ekan_siirto(self):
        return input("Ensimmäisen pelaajan siirto: ")

    @abstractmethod
    def _pyyda_tokan_siirto(self, ekan_siirto):
        pass

    def _nayta_tokan_siirto(self, siirto):
        pass

    def _aseta_ekan_siirto(self, siirto):
        pass

    def _onko_ok_siirto(self, siirto):
        return siirto in ("k", "p", "s")
