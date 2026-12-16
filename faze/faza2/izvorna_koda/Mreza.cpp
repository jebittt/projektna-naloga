#include "Mreza.h"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <limits>
#include <locale>

namespace {
std::string vrstica(std::istream& f) {
    std::string s;
    while (std::getline(f, s)) {
        auto a = s.find_first_not_of(" \t\r");
        if (a != std::string::npos) return s.substr(a, s.find_last_not_of(" \t\r")-a+1);
    }
    throw std::runtime_error("Nepricakovan konec ASCII mreze.");
}
void pogoj(bool ok, const std::string& msg) { if (!ok) throw std::runtime_error(msg); }
std::size_t stevilo(const std::string& s) {
    std::istringstream v(s); long long n; std::string ost;
    pogoj(bool(v >> n) && n > 0 && n <= std::numeric_limits<std::uint32_t>::max() && !(v >> ost), "Neveljavno stevilo: " + s);
    return static_cast<std::size_t>(n);
}
std::size_t glava(std::istream& f, const std::string& ime) {
    auto s = vrstica(f);
    pogoj(s.rfind(ime+" ",0)==0, "Pricakovana glava: "+ime);
    return stevilo(s.substr(ime.size()+1));
}
double parameter(std::istream& f, const std::string& ime) {
    auto s=vrstica(f);
    pogoj(s.rfind(ime+":",0)==0,"Manjka parameter "+ime);
    std::istringstream v(s.substr(ime.size()+1)); v.imbue(std::locale::classic());
    double x; std::string ost;
    pogoj(bool(v >> x) && std::isfinite(x) && !(v >> ost),"Neveljaven parameter "+ime);
    return x;
}
bool pravilenID(long long id, std::size_t n) { return id>=0 && static_cast<unsigned long long>(id)<n; }
}
Mreza Mreza::preberi(const std::filesystem::path& pot) {
    std::ifstream f(pot); pogoj(bool(f),"Ne morem odpreti mreze: "+pot.string());
    Mreza m;
    const auto N=glava(f,"tocke"); m.tocke.resize(N);
    std::vector<bool> videni(N,false);
    for (std::size_t i=0;i<N;++i) {
        auto s=vrstica(f);
        std::istringstream v(s); v.imbue(std::locale::classic());
        long long id; char a,b; double x,y; std::string ost;
        pogoj(bool(v>>id>>a>>x>>b>>y) && a==';' && b==',' && !(v>>ost) &&
            pravilenID(id,N) && !videni[id] && std::isfinite(x) && std::isfinite(y),"Neveljavno/podvojeno vozlisce: "+s);
        m.tocke[id]={x,y}; videni[id]=true;
    }
    const auto M=glava(f,"celice"); m.celice.resize(M);
    videni.assign(M,false);
    for (std::size_t i=0;i<M;++i) {
        auto s=vrstica(f); std::istringstream v(s);
        long long id,pt; char locilo; std::string ost;
        pogoj(bool(v>>id>>locilo) && locilo==';' && pravilenID(id,M) && !videni[id],"Neveljavna celica: "+s);
        auto& c=m.celice[id];
        for (int j=0;j<4;++j) {
            if (j) pogoj(bool(v>>locilo)&&locilo==',',"Manjkajoca vejica: "+s);
            pogoj(bool(v>>pt)&&pravilenID(pt,N),"Neveljaven ID oglisca: "+s);
            c[j]=static_cast<std::uint32_t>(pt);
            for (int k=0;k<j;++k) pogoj(c[k]!=c[j],"Podvojeno oglisce: "+s);
        }
        pogoj(!(v>>ost),"Odvecni podatki celice: "+s); videni[id]=true;
    }
    // Vhodna mreza je kvadratna, koordinate so v metrih.
    const auto &c0=m.celice[0];
    m.dx=std::abs(m.tocke[c0[3]].x-m.tocke[c0[0]].x);
    pogoj(std::isfinite(m.dx)&&m.dx>0,"Neveljaven razmik mreze.");
    for (const auto& c:m.celice) {
        const auto &a=m.tocke[c[0]], &b=m.tocke[c[1]], &d=m.tocke[c[2]], &e=m.tocke[c[3]];
        auto blizu=[&](double x,double y){return std::abs(x-y)<=1e-6*m.dx;};
        pogoj(blizu(b.x,a.x)&&blizu(b.y,a.y-m.dx)&&blizu(d.x,a.x+m.dx)&&blizu(d.y,b.y)
             &&blizu(e.x,d.x)&&blizu(e.y,a.y),"Celica ni kvadrat ali oglisca niso pravilno urejena.");
    }
    const auto K=glava(f,"robni pogoji");
    videni.assign(N,false);
    for (std::size_t g=0;g<K;++g) {
        auto s=vrstica(f); std::istringstream v(s);
        std::string oznaka,tip; long long id; char dvopicje;
        pogoj(bool(v>>oznaka>>id>>dvopicje)&&oznaka=="pogoj"&&id>0&&id<=std::numeric_limits<std::uint32_t>::max()&&dvopicje==':',"Neveljaven robni pogoj: "+s);
        std::getline(v>>std::ws,tip);
        pogoj(tip=="temperatura"||tip=="prestop"||tip=="toplotni tok","Neznan robni pogoj: "+tip);
        for (const auto& r:m.robniPogoji) pogoj(r.id!=id,"Podvojen ID robnega pogoja.");
        RobniPogoj r{static_cast<std::uint32_t>(id),tip,parameter(f,tip=="toplotni tok" ? tip : "temperatura"),0.0,{}};
        if (tip=="prestop") { r.h=parameter(f,"koeficient prestopa"); pogoj(r.h>=0,"Negativen h."); }
        auto n=stevilo(vrstica(f)); pogoj(n<=N,"Prevec robnih vozlisc.");
        for (std::size_t j=0;j<n;++j) {
            auto line=vrstica(f); std::istringstream u(line); long long pt; std::string ost;
            pogoj(bool(u>>pt)&&pravilenID(pt,N)&&!videni[pt]&&!(u>>ost),"Neveljavno/podvojeno robno vozlisce: "+line);
            videni[pt]=true; r.vozlisca.push_back(static_cast<std::uint32_t>(pt));
        }
        m.robniPogoji.push_back(std::move(r));
    }
    std::string s; while(std::getline(f,s)) pogoj(s.find_first_not_of(" \t\r")==std::string::npos,"Odvecni podatki na koncu mreze.");
    return m;
}

