#include "Resevalnik.h"
#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <stdexcept>

namespace {
// Koeficiente beremo iz CSR brez diagonale. Pri stirih sosedih
// razpisemo vsoto; splosna zanka velja tudi za ostale vrstice.
inline double posodobi(const MatrikaCSR& A,std::uint64_t i,const std::vector<double>& T) {
    auto p=A.zacetek[i], konec=A.zacetek[i+1];
    const auto* j=A.stolpci.data();
    const auto* v=A.koeficienti.data();
    double s=A.b[i];
    if(konec-p==4) {
        s-=v[p]*T[j[p]];
        s-=v[p+1]*T[j[p+1]];
        s-=v[p+2]*T[j[p+2]];
        s-=v[p+3]*T[j[p+3]];
    } else for(;p<konec;++p) s-=v[p]*T[j[p]];
    return s*A.invDiag[i];
}
// Napredek je namerno izven casovnega intervala posameznih blokov.
void napredek(const char* metoda,const Resitev& r) {
    std::cerr<<metoda<<": "<<r.iteracije<<" iteracij, max dT="<<r.sprememba<<"\n";
}
void preveri(const Resitev& r) {
    if(!std::isfinite(r.sprememba) ||
       !std::all_of(r.T.begin(),r.T.end(),[](double x){return std::isfinite(x);}))
        throw std::runtime_error("Iteracija je dala nekoncne temperature.");
}
}
Resitev jacobi(const MatrikaCSR& A,double tol,std::uint64_t maxit) {
    Resitev r; r.T.assign(A.N,0.0);
    std::vector<double> nova(A.N,0.0);
    using Ura=std::chrono::steady_clock;
    auto zacetek=Ura::now();
    for(std::uint64_t it=1;it<=maxit;++it) {
        double d=0;
        for(std::uint64_t i=0;i<A.N;++i) {
            nova[i]=posodobi(A,i,r.T);
            d=std::max(d,std::abs(nova[i]-r.T[i]));
        }
        r.T.swap(nova); r.iteracije=it; r.sprememba=d;
        if(d<=tol) { r.konvergiral=true; break; }
        if(it%10000==0) {
            r.cas+=std::chrono::duration<double>(Ura::now()-zacetek).count();
            preveri(r); napredek("Jacobi",r); zacetek=Ura::now();
        }
    }
    r.cas+=std::chrono::duration<double>(Ura::now()-zacetek).count();
    preveri(r); r.ostanek=A.ostanek(r.T);
    return r;
}
Resitev gaussSeidel(const MatrikaCSR& A,double tol,std::uint64_t maxit) {
    Resitev r; r.T.assign(A.N,0.0);
    using Ura=std::chrono::steady_clock;
    auto zacetek=Ura::now();
    for(std::uint64_t it=1;it<=maxit;++it) {
        double d=0;
        for(std::uint64_t i=0;i<A.N;++i) {
            const double stara=r.T[i];
            r.T[i]=posodobi(A,i,r.T); // nove vrednosti so takoj na voljo
            d=std::max(d,std::abs(r.T[i]-stara));
        }
        r.iteracije=it; r.sprememba=d;
        if(d<=tol) { r.konvergiral=true; break; }
        if(it%10000==0) {
            r.cas+=std::chrono::duration<double>(Ura::now()-zacetek).count();
            preveri(r); napredek("Gauss-Seidel",r); zacetek=Ura::now();
        }
    }
    r.cas+=std::chrono::duration<double>(Ura::now()-zacetek).count();
    preveri(r); r.ostanek=A.ostanek(r.T);
    return r;
}

