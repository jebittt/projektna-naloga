# Iz mape faza2: .\zazeni.ps1 [-Primer vse|primer_predloga_projekt|lopatica_mreza|...]
param([string]$Primer="vse", [switch]$BrezPrevajanja,
      [string]$Izhod="rezultati", [long]$Maxit=5000000)
$ErrorActionPreference="Stop"
Push-Location $PSScriptRoot
try {
    $primeri=@("primer_predloga_projekt","lopatica_mreza","lopatica_mreza_r1","lopatica_mreza_r2","lopatica_mreza_r3")
    if ($Primer -ne "vse") {
        if ($Primer -notin $primeri) { throw "Neznan primer: $Primer" }
        $primeri=@($Primer)
    }
    New-Item -ItemType Directory -Force build | Out-Null
    if (-not $BrezPrevajanja) {
        & g++ -std=c++17 -O3 -Wall -Wextra -Wpedantic izvorna_koda/main.cpp izvorna_koda/Mreza.cpp izvorna_koda/MatrikaCSR.cpp izvorna_koda/Resevalnik.cpp izvorna_koda/VTK.cpp -o build/jedro.exe
        if ($LASTEXITCODE -ne 0) { throw "Prevajanje ni uspelo." }
    }
    foreach ($ime in $primeri) {
        & ./build/jedro.exe "../faza1/vhodni_podatki/$ime.txt" "../faza1/rezultati/binarne_datoteke/${ime}_sistem.bin" $Izhod $Maxit
        if ($LASTEXITCODE -ne 0) { throw "Neuspesen izracun: $ime" }
    }
} finally { Pop-Location }

