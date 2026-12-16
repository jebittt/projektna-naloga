#include "VTK.h"
#include <fstream>
#include <iomanip>
#include <locale>
#include <stdexcept>
void zapisiVTK(const std::filesystem::path& pot,const Mreza& m,
               const std::vector<double>& GS,const std::vector<double>& J) {
    if(GS.size()!=m.tocke.size()||J.size()!=m.tocke.size()) throw std::runtime_error("Neujemanje velikosti VTK.");
    std::ofstream f(pot);
    if(!f) throw std::runtime_error("VTK datoteke ni mogoce ustvariti.");
    f.imbue(std::locale::classic()); f<<std::setprecision(17);
    f<<"# vtk DataFile Version 3.0\nTemperatura lopatice [deg C], koordinate [m]\nASCII\nDATASET UNSTRUCTURED_GRID\n";
    f<<"POINTS "<<m.tocke.size()<<" double\n";
    for(auto t:m.tocke) f<<t.x<<" "<<t.y<<" 0\n";
    f<<"CELLS "<<m.celice.size()<<" "<<5*m.celice.size()<<"\n";
    for(const auto& c:m.celice) f<<"4 "<<c[0]<<" "<<c[1]<<" "<<c[2]<<" "<<c[3]<<"\n";
    f<<"CELL_TYPES "<<m.celice.size()<<"\n";
    for(std::size_t i=0;i<m.celice.size();++i) f<<"9\n";
    f<<"POINT_DATA "<<m.tocke.size()<<"\n";
    auto polje=[&](const char* ime,const std::vector<double>& T) {
        f<<"SCALARS "<<ime<<" double 1\nLOOKUP_TABLE default\n";
        for(double t:T) f<<t<<"\n";
    };
    polje("T_GS",GS); polje("T_Jacobi",J);
    if(!f) throw std::runtime_error("Nepopoln zapis VTK.");
}

