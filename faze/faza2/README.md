# Faza 2 – Računsko jedro v C++

Serijsko reševanje stacionarnega prevoda toplote v prerezu hlajene turbinske lopatice. Program prebere originalno ASCII mrežo in binarni linearni sistem iz [prve faze](../faza1/README.md), reši sistem z Jacobijevo in Gauss-Seidlovo metodo, izmeri čas reševanja in izvozi obe temperaturni polji v VTK.

[Končno poročilo (PDF)](porocilo/porocilo_faza2.pdf) · [Meritve (CSV)](rezultati/meritve/vse_meritve.csv)

## 1. Zahteve in zagon

- Za računsko jedro zadostuje prevajalnik s podporo **C++17**; zunanje numerične knjižnice niso potrebne.
- Prevajanje in meritve so izvedeni na Windows z MSYS2 UCRT64 g++ 16.2.0.
- Python in ParaView sta potrebna le za dodatna preverjanja oziroma vizualizacijo.
- Vhodne datoteke so že v repozitoriju, zato predhodni zagon MATLAB-a ni potreben.

V PowerShellu iz mape `faze/faza2`:

```powershell
# Hiter preizkus, ločen od predloženih rezultatov
.\zazeni.ps1 -Primer primer_predloga_projekt -Izhod build/preizkus

# Osnovna mreža lopatice
.\zazeni.ps1 -Primer lopatica_mreza

# Vseh pet primerov
.\zazeni.ps1
```

Z možnostjo `-BrezPrevajanja` uporabimo že prevedeno jedro, z `-Izhod` določimo izhodno mapo, z `-Maxit` pa največje število iteracij. Privzeti izhod je `rezultati/`. Ponovni zagon lahko prepiše VTK in posamezne meritve; za preizkušanje zato priporočamo `-Izhod build/preizkus`.

Če PowerShell blokira skripte, lahko program prevedemo in zaženemo neposredno:

```powershell
New-Item -ItemType Directory -Force build | Out-Null
g++ -std=c++17 -O3 -Wall -Wextra -Wpedantic izvorna_koda/main.cpp izvorna_koda/Mreza.cpp izvorna_koda/MatrikaCSR.cpp izvorna_koda/Resevalnik.cpp izvorna_koda/VTK.cpp -o build/jedro.exe
.\build\jedro.exe ../faza1/vhodni_podatki/lopatica_mreza.txt ../faza1/rezultati/binarne_datoteke/lopatica_mreza_sistem.bin build/preizkus
```

Na Linuxu je pripravljen `bash zazeni.sh` (ali `bash zazeni.sh lopatica_mreza`); izvedba na Linuxu še ni bila praktično preverjena.

## 2. Zgradba računskega jedra

| Modul | Naloga |
| --- | --- |
| [main.cpp](izvorna_koda/main.cpp) | Vodenje programa, preverjanje skladnosti vhodov in zapis meritev |
| [Mreza](izvorna_koda/Mreza.cpp) | Branje ASCII koordinat, povezljivosti in robnih skupin |
| [MatrikaCSR](izvorna_koda/MatrikaCSR.cpp) | Uvoz in preverjanje binarnega sistema, priprava diagonale |
| [Resevalnik](izvorna_koda/Resevalnik.cpp) | Jacobi, Gauss-Seidel, kriterij konvergence, merjenje časa in ostanek |
| [VTK](izvorna_koda/VTK.cpp) | Izvoz geometrije in obeh temperaturnih polj |

### Vhodni podatki

- `../faza1/vhodni_podatki/`: pet originalnih ASCII mrež (zgled s 16 vozlišči in štiri gostote mreže lopatice).
- `../faza1/rezultati/binarne_datoteke/`: binarni sistemi CSR in kontrolne binarne geometrije.
- `../faza1/rezultati/izpisi/`: referenčne MATLAB rešitve za zgled in tri mreže lopatice.

ASCII bralnik preveri glave `tocke N` in `celice M`, zapise `ID;x,y`, podvojene ID-je, območje indeksov, povezljivost, kvadratne celice in orientacijo. Geometrija ostane v metrih; binarna geometrija iz prve faze ni nadomestilo za ASCII branje.

Nespremenjen binarni format CSR (little-endian, brez dopolnilnih bajtov):

| Polje | Tip | Število elementov |
| --- | --- | ---: |
| N | uint64 | 1 |
| nnz | uint64 | 1 |
| row_ptr | uint64 | N+1 |
| col_idx | uint32 | nnz |
| values | double (IEEE 754) | nnz |
| b | double | N |

Velikost je 24 + 16N + 12nnz bajtov. Odmiki in stolpci so ničelno indeksirani. Preverimo velikost datoteke, odmike, urejenost stolpcev, končnost vrednosti, neničelno diagonalo ter skladnost imena in dimenzije sistema z mrežo. Podrobnejša specifikacija je v [prvi fazi](../faza1/README.md#binarni-format-za-naslednjo-fazo).

## 3. Iterativno reševanje

Obe metodi začneta z ničelnim približkom. Jacobi uporablja dva vektorja, Gauss-Seidel pa sproti posodablja enega. Pred iteracijami se pripravi CSR brez diagonalnih elementov in inverz diagonale. Pri štirih sosedih je vsota eksplicitno razpisana, sicer velja splošna zanka.

Kriterij ustavitve po razdelku 5.2 navodil je **max |T(k+1) − T(k)| ≤ 10⁻⁶ °C**, preverjen vsako iteracijo. Privzeta zgornja meja je 5.000.000 iteracij. Če metoda ne konvergira, program opozori na neuspeh in vrne kodo 3; VTK se ne zapiše.

Ostanek ||b − AT||∞ izračunamo ločeno na izvorni matriki in ga ne uporabljamo kot kriterij ustavitve. Čas merimo z `std::chrono::steady_clock` samo znotraj iteracijskih blokov, brez branja, predpriprave, začetnih alokacij, vmesnih izpisov, končnega ostanka in pisanja datotek.

## 4. Izmerjeni rezultati

Vseh deset reševanj je konvergiralo. Meritve so posamezni serijski zagoni na AMD Ryzen 5 4600H, Windows, g++ 16.2.0, optimizacija `-O3` (brez OpenMP); niso povprečja več ponovitev.

| Mreža | Vozlišča | Jacobi: iteracije | Čas [s] | GS: iteracije | Čas [s] |
| --- | ---: | ---: | ---: | ---: | ---: |
| Osnovna | 5.152 | 12.807 | 0,178 | 6.735 | 0,181 |
| r1 | 19.837 | 46.176 | 2,541 | 24.372 | 1,956 |
| r2 | 77.785 | 164.420 | 46,708 | 87.340 | 35,502 |
| r3 | 307.993 | 576.384 | 666,347 | 308.641 | 551,453 |

Gauss-Seidlova metoda potrebuje približno polovico Jacobijevih iteracij. Na najgostejši mreži je največja razlika temperaturnih polj približno 0,02935 K. Za r3 neposredna MATLAB referenca ni na voljo; primerjava metod zato ni neodvisna referenčna rešitev.

Celotne meritve so v [vse_meritve.csv](rezultati/meritve/vse_meritve.csv), razmerja med metodama v [primerjava.csv](rezultati/meritve/primerjava.csv) in okolje v [okolje_meritev.txt](rezultati/testi/okolje_meritev.txt).

## 5. Izhodne datoteke in preverjanja

| Mapa | Vsebina |
| --- | --- |
| [rezultati/meritve](rezultati/meritve/) | CSV za posamezne mreže in združena primerjava |
| [rezultati/vtk](rezultati/vtk/) | Pet legacy ASCII VTK, štirikotne celice in polji `T_GS`, `T_Jacobi` kot POINT_DATA |
| [rezultati/testi](rezultati/testi/) | Neodvisni testi, napake, ostanki, energijska bilanca in okolje meritev |
| [rezultati/slike](rezultati/slike/) | Tri slike iz ParaView in dodatne neodvisne kontrolne slike |
| [testi](testi/) | Skripte za numerične kontrole, negativne teste, kontrolne slike in pripravo poročila |
| [porocilo](porocilo/) | Končni PDF, samostojni LaTeX projekt in ZIP za Overleaf |
| `build/` | Lokalno prevedeno jedro, ki ni del repozitorija |

Za dodatne kontrole namestimo odvisnosti za Python in (na Windows) najprej prevedemo jedro, npr. s hitrim preizkusom iz 1. razdelka:

```powershell
python -m pip install numpy scipy pyvista matplotlib
python testi/test_napak.py
python testi/preveri_rezultate.py
```

Negativni testi trenutno uporabljajo Windows izvršno datoteko `build/jedro.exe`. Neodvisno preverjanje primerja ASCII in binarno geometrijo, ponovno sestavljen A in b, VTK (koordinate, celice in oba skalarja), referenčne temperature, ostanek in energijsko bilanco. Rezultati so dokumentirani v [povzetku preverjanj](rezultati/testi/povzetek_preverjanj.txt) in [preverjanja.csv](rezultati/testi/preverjanja.csv). Za kontrolni izris lahko zaženemo `python testi/narisi_kontrolne_slike.py`. Pri nepopolnih rezultatih je na voljo `--delno` za `preveri_rezultate.py`.

## 6. ParaView

Za osnovno mrežo so pripravljene tri vizualizacije iz ParaView:

| Gauss-Seidel | Jacobi |
| --- | --- |
| ![Gauss-Seidel](rezultati/slike/paraview_GS.png) | ![Jacobi](rezultati/slike/paraview_Jacobi.png) |

![Razlika temperatur GS − Jacobi](rezultati/slike/paraview_razlika.png)

Za ponovitev odprite `rezultati/vtk/lopatica_mreza.vtk` v ParaView (File > Open, Apply). Izberite Surface in pogled vzdolž osi z. Prikažite `T_GS` in `T_Jacobi` z enakim temperaturnim razponom. Za razliko uporabite Calculator z izrazom `T_GS-T_Jacobi` ter simetrično barvno lestvico okoli nič.

Za avtomatiziran ponovni izvoz je pripravljena skripta `pvpython izvozi_paraview.py`. Izvoz iz skripte ni bil praktično preverjen v okolju prvotnih meritev; končne tri slike so bile nato izdelane v ParaView in vključene v poročilo.

## 7. Poročilo

- [Končno poročilo – 4 strani (PDF)](porocilo/porocilo_faza2.pdf)
