#!/usr/bin/env bash
# Na Linuxu: bash zazeni.sh [vse|ime_mreze]
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
g++ -std=c++17 -O3 -Wall -Wextra -Wpedantic izvorna_koda/main.cpp izvorna_koda/Mreza.cpp izvorna_koda/MatrikaCSR.cpp izvorna_koda/Resevalnik.cpp izvorna_koda/VTK.cpp -o build/jedro
primeri=(primer_predloga_projekt lopatica_mreza lopatica_mreza_r1 lopatica_mreza_r2 lopatica_mreza_r3)
if [[ "${1:-vse}" != "vse" ]]; then
    case "$1" in
        primer_predloga_projekt|lopatica_mreza|lopatica_mreza_r1|lopatica_mreza_r2|lopatica_mreza_r3) primeri=("$1");;
        *) echo "Neznan primer: $1" >&2; exit 2;;
    esac
fi
for ime in "${primeri[@]}"; do
    ./build/jedro "../faza1/vhodni_podatki/$ime.txt" "../faza1/rezultati/binarne_datoteke/${ime}_sistem.bin" rezultati
done

