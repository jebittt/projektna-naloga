#include "Mreza.h"
#include "MatrikaCSR.h"
#include "Resevalnik.h"
#include "VTK.h"
#include <algorithm>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>

namespace fs=std::filesystem;
double razlika(const std::vector<double>& a,const std::vector<double>& b) {
    double d=0; for(std::size_t i=0;i<a.size();++i) d=std::max(d,std::abs(a[i]-b[i])); return d;
}
int main(int argc,char** argv) {
    try {
        if(argc!=4 && argc!=5) {
            std::cerr<<"Uporaba: jedro <mreza.txt> <sistem.bin> <izhodna_mapa> [maxit]\n";
            return 2;
        }
        const double tol=1e-6;
        const std::uint64_t maxit=argc==5 ? std::stoull(argv[4]) : 5000000ULL;
        if(maxit==0 || maxit>1000000000ULL) throw std::runtime_error("Neveljaven maxit.");
        const fs::path vhod=argv[1], sistem=argv[2], izhod=argv[3];
        const std::string ime=vhod.stem().string();
        if(sistem.stem().string()!=ime+"_sistem") throw std::runtime_error("Imeni mreze in sistema se ne ujemata.");
        auto m=Mreza::preberi(vhod);
        auto A=MatrikaCSR::preberi(sistem);
        if(m.tocke.size()!=A.N) throw std::runtime_error("Dimenziji sistema in mreze se ne ujemata.");
        fs::create_directories(izhod/"vtk");
        fs::create_directories(izhod/"meritve");
        std::cout<<ime<<": "<<A.N<<" vozlisc, "<<m.celice.size()<<" celic, nnz="<<A.nnz<<std::endl;
        auto J=jacobi(A,tol,maxit);
        auto izpisi=[&](const char* metoda,const Resitev& r) {
            const auto mm=std::minmax_element(r.T.begin(),r.T.end());
            std::cout<<std::setprecision(12)<<metoda<<" iteracije="<<r.iteracije<<" cas="<<r.cas
                     <<" s, dT="<<r.sprememba<<", ostanek="<<r.ostanek<<", Tmin="<<*mm.first<<", Tmax="<<*mm.second
                     <<", konvergiral="<<r.konvergiral<<std::endl;
            if(!r.konvergiral) std::cerr<<"OPOZORILO: "<<metoda<<" ni konvergirala.\n";
        };
        izpisi("Jacobi",J);
        auto G=gaussSeidel(A,tol,maxit); izpisi("Gauss-Seidel",G);
        const double d=razlika(J.T,G.T);
        std::cout<<"max |T_GS-T_Jacobi|="<<d<<std::endl;
        std::ofstream f(izhod/"meritve"/(ime+".csv"));
        if(!f) throw std::runtime_error("Ni mogoce zapisati meritev.");
        f<<std::setprecision(17)<<"mreza,N,M,nnz,dx_m,metoda,iteracije,cas_s,max_dT,ostanek,Tmin,Tmax,konvergiral,max_razlika\n";
        auto shrani=[&](const char* metoda,const Resitev& r) {
            auto mm=std::minmax_element(r.T.begin(),r.T.end());
            f<<ime<<","<<A.N<<","<<m.celice.size()<<","<<A.nnz<<","<<m.dx<<","<<metoda<<","<<r.iteracije<<","<<r.cas<<","<<r.sprememba<<","<<r.ostanek<<","<<*mm.first<<","<<*mm.second<<","<<r.konvergiral<<","<<d<<"\n";
        };
        shrani("Jacobi",J); shrani("Gauss-Seidel",G); f.close();
        if(!f) throw std::runtime_error("Nepopoln zapis meritev.");
        if(!J.konvergiral||!G.konvergiral) return 3;
        zapisiVTK(izhod/"vtk"/(ime+".vtk"),m,G.T,J.T);
        return 0;
    } catch(const std::exception& e) {std::cerr<<"NAPAKA: "<<e.what()<<"\n"; return 1;}
}

