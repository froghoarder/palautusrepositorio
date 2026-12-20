---
description: 'Katselmoi koodi kurssin periaatteiden mukaan'
agent: 'ask'
---
Katselmoi projektin koodi ja raportoi löydökset listana. Pidä mielessä erityisesti:

- Laatuattribuutit: 
    Kapselointi
    Korkea koheesion aste
    Riippuvuuksien vähäisyys
    Toisteettomuus
    Testattavuus
    Selkeys
    Yksinkertaisuus
- toisteinen koodi ja DRY-periaatteen rikkomukset
- turhat riippuvuudet
- testien kattavuus ja laatu
- tietoturva

Toimi näin:

- katselmointi kohdistuu koko projektiin, eikä sitä saa rajata git diffiin eli viimeisimpiin muutoksiin
- agentti muodostaa ensin luettelon projektin kaikista lähdekoodi- ja testitiedostoista ja käy jokaisen läpi
- agentti tekee katselmoinnin itse, eikä delegoi sitä aliagentille
- agentti ei muuta tiedostoja katselmoinnin aikana
- jokainen näkökulma käsitellään omassa osiossaan, ja jos jostain näkökulmasta ei löydy huomautettavaa, se kerrotaan perusteluineen
- jokaisesta löydöksestä kerrotaan tiedosto ja rivit sekä korjausehdotus
- raportin lopussa luetellaan kaikki läpikäydyt tiedostot
