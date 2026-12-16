#pragma once
#include <cstdint>
#include <filesystem>
#include <vector>

class MatrikaCSR {
public:
    std::uint64_t N=0, nnz=0;
    std::vector<std::uint64_t> row_ptr;
    std::vector<std::uint32_t> col_idx;
    std::vector<double> values, b, diagonala;
    // CSR brez diagonale: iteracijska zanka ne potrebuje pogoja j != i.
    std::vector<std::uint64_t> zacetek;
    std::vector<std::uint32_t> stolpci;
    std::vector<double> koeficienti, invDiag;
    static MatrikaCSR preberi(const std::filesystem::path& pot);
    double ostanek(const std::vector<double>& T) const;
};

