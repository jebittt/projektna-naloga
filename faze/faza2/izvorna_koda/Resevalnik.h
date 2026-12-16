#pragma once
#include "MatrikaCSR.h"
#include <cstdint>
#include <vector>
struct Resitev {
    std::vector<double> T;
    std::uint64_t iteracije=0;
    double cas=0, sprememba=0, ostanek=0;
    bool konvergiral=false;
};
Resitev jacobi(const MatrikaCSR& A,double tol,std::uint64_t maxit);
Resitev gaussSeidel(const MatrikaCSR& A,double tol,std::uint64_t maxit);

