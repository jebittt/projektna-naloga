# Izračun porazdelitve temperature v prerezu hlajene turbinske lopatice

Projektna naloga pri predmetu **Napredna računalniška orodja (NRO)**, Fakulteta za strojništvo, Univerza v Ljubljani, študijsko leto 2026/27.

Avtor: **Jaka Jaki**

Obravnavamo stacionarni prevod toplote v dvodimenzionalnem prerezu turbinske lopatice z osmimi hladilnimi kanali. Diskretizacija z metodo končnih razlik vodi do redkega linearnega sistema **A T = b**. V prvi fazi sistem sestavimo in preverimo v MATLAB-u, v drugi pa ga rešimo z lastnim računskim jedrom v C++.

## Fazi projekta

| Faza | Vsebina | Navodila | Poročilo |
| --- | --- | --- | --- |
| 1 | Branje mreže, sestava in preverjanje sistema, binarni izvoz (MATLAB) | [README](faze/faza1/README.md) | [PDF](faze/faza1/porocilo/porocilo_faza1.pdf) |
| 2 | Branje ASCII in CSR, Jacobi, Gauss-Seidel, meritve, VTK in ParaView (C++17) | [README](faze/faza2/README.md) | [PDF](faze/faza2/porocilo/porocilo_faza2.pdf) |

## Struktura repozitorija

```text
projektna-naloga/
├── README.md
├── .gitignore
└── faze/
    ├── faza1/
    │   ├── matlab/
    │   ├── vhodni_podatki/
    │   ├── rezultati/
    │   └── porocilo/
    └── faza2/
        ├── izvorna_koda/
        ├── vhodni_podatki/
        ├── rezultati/
        ├── testi/
        ├── porocilo/
        ├── zazeni.ps1
        └── zazeni.sh
```

Druga faza ponovno uporabi originalne mreže in binarne sisteme iz prve faze; vhodnih podatkov ne podvajamo. V repozitoriju so že vključeni potrebni vhodi in izračunani rezultati, zato za ponovitev druge faze ni treba predhodno zagnati MATLAB-a.

## Hiter zagon

**Faza 1:** v MATLAB-u odprite mapo `faze/faza1` in izvedite:

```matlab
run('matlab/main.m')
```

**Faza 2:** v PowerShellu iz korena projekta (potreben je prevajalnik g++ s podporo C++17):

```powershell
cd faze/faza2
.\zazeni.ps1 -Primer primer_predloga_projekt -Izhod build/preizkus
```

Zgornji ukaz prevede jedro in izvede referenčni primer brez prepisovanja predloženih rezultatov. Za vse primere, ročno prevajanje, neodvisne teste in ParaView glejte [navodila druge faze](faze/faza2/README.md).

## Rezultati druge faze

Obe metodi sta konvergirali na vseh petih mrežah pri kriteriju največje spremembe temperature ≤ 10⁻⁶ °C.

![Temperaturno polje osnovne mreže, Gauss-Seidlova metoda](faze/faza2/rezultati/slike/paraview_GS.png)

- [Meritve vseh petih primerov (CSV)](faze/faza2/rezultati/meritve/vse_meritve.csv)
- [Povzetek preverjanj](faze/faza2/rezultati/testi/povzetek_preverjanj.txt)
- [Končno poročilo druge faze (PDF)](faze/faza2/porocilo/porocilo_faza2.pdf)
