#include "MatrikaCSR.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <limits>
#include <stdexcept>
#include <type_traits>
namespace {
void zahtevaj(bool ok,const char* msg) { if(!ok) throw std::runtime_error(msg); }
template<class T> void preberiBlok(std::ifstream& f,T* p,std::size_t n) {
    if(n && !f.read(reinterpret_cast<char*>(p),static_cast<std::streamsize>(n*sizeof(T))))
        throw std::runtime_error("Nepopolna binarna datoteka.");
}
}
MatrikaCSR MatrikaCSR::preberi(const std::filesystem::path& pot) {
    static_assert(sizeof(double)==8 && std::numeric_limits<double>::is_iec559);
    const std::uint16_t endian=1;
    zahtevaj(*reinterpret_cast<const unsigned char*>(&endian)==1,"Potreben je little-endian sistem.");
    std::ifstream f(pot,std::ios::binary);
    zahtevaj(bool(f),"Binarne datoteke ni mogoce odpreti.");
    MatrikaCSR a;
    preberiBlok(f,&a.N,1); preberiBlok(f,&a.nnz,1);
    zahtevaj(a.N>0 && a.N<=std::numeric_limits<std::uint32_t>::max() &&
             a.nnz>=a.N && a.nnz<=(std::numeric_limits<std::uint64_t>::max()-24-16*a.N)/12,
             "Neveljavna dimenzija CSR.");
    zahtevaj(std::filesystem::file_size(pot)==24+16*a.N+12*a.nnz,"Napacna dolzina CSR datoteke.");
    a.row_ptr.resize(a.N+1); a.col_idx.resize(a.nnz); a.values.resize(a.nnz); a.b.resize(a.N);
    preberiBlok(f,a.row_ptr.data(),a.row_ptr.size()); preberiBlok(f,a.col_idx.data(),a.nnz);
    preberiBlok(f,a.values.data(),a.nnz); preberiBlok(f,a.b.data(),a.N);
    zahtevaj(a.row_ptr.front()==0 && a.row_ptr.back()==a.nnz,"Napacni odmiki CSR.");
    a.diagonala.resize(a.N); a.invDiag.resize(a.N); a.zacetek.resize(a.N+1);
    a.stolpci.reserve(a.nnz-a.N); a.koeficienti.reserve(a.nnz-a.N);
    for(std::uint64_t i=0;i<a.N;++i) {
        const auto p0=a.row_ptr[i], p1=a.row_ptr[i+1];
        zahtevaj(p0<p1 && p1<=a.nnz,"Prazna vrstica ali napacni odmiki CSR.");
        zahtevaj(std::isfinite(a.b[i]),"Nekoncna vrednost b.");
        bool nasel=false;
        a.zacetek[i]=a.stolpci.size();
        for(auto p=p0;p<p1;++p) {
            const auto j=a.col_idx[p]; const double v=a.values[p];
            zahtevaj(j<a.N && (p==p0||a.col_idx[p-1]<j) && std::isfinite(v) && v!=0.0,"Neveljavna vrednost ali stolpec CSR.");
            if(j==i) { a.diagonala[i]=v; a.invDiag[i]=1.0/v; nasel=true; }
            else { a.stolpci.push_back(j); a.koeficienti.push_back(v); }
        }
        zahtevaj(nasel && std::isfinite(a.invDiag[i]),"Manjka veljavna diagonala.");
    }
    a.zacetek[a.N]=a.stolpci.size();
    return a;
}
double MatrikaCSR::ostanek(const std::vector<double>& T) const {
    if(T.size()!=N) throw std::runtime_error("Napacna dimenzija T.");
    double r=0;
    for(std::uint64_t i=0;i<N;++i) {
        double s=0;
        for(auto p=row_ptr[i];p<row_ptr[i+1];++p) s+=values[p]*T[col_idx[p]];
        if(!std::isfinite(s)) throw std::runtime_error("Nekoncen ostanek.");
        r=std::max(r,std::abs(b[i]-s));
    }
    return r;
}

