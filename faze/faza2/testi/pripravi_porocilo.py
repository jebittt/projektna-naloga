"""Iz dejanskih CSV in JSON rezultatov pripravi LaTeX tabele ter Overleaf ZIP."""
from pathlib import Path
import csv
import json
import zipfile

root=Path(__file__).resolve().parents[1]
rez=root/"rezultati"
out=root/"porocilo/overleaf"
out.mkdir(exist_ok=True,parents=True)
imena=["primer_predloga_projekt","lopatica_mreza","lopatica_mreza_r1",
       "lopatica_mreza_r2","lopatica_mreza_r3"]
nazivi=["Zgled","Osnovna","r1","r2","r3"]
podatki={}
vse=[]
for ime in imena:
    pot=rez/"meritve"/(ime+".csv")
    if pot.exists():
        p=list(csv.DictReader(pot.open()))
        if len(p)==2 and all(r["konvergiral"]=="1" for r in p):
            podatki[ime]={r["metoda"]:r for r in p}
            vse+=p
if vse:
    with (rez/"meritve"/"vse_meritve.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=vse[0].keys()); w.writeheader(); w.writerows(vse)
kontrole=json.loads((rez/"testi"/"preverjanja.json").read_text(encoding="utf-8"))
kontrole={(r["mreza"],r["metoda"]):r for r in kontrole}
def n(x):
    return r"\num{"+str(x)+"}"
def f(x,sign=4):
    return "--" if x is None else n(f"{float(x):.{sign}g}")
def makro(ime,v):
    return "\\newcommand{\\"+ime+"}{"+v+"}\n"
def cas(x):
    return n(f"{float(x):.4g}")
rows=[]; checks=[]; primerjave=[]
for ime,naziv in zip(imena[1:],nazivi[1:]):
    if ime not in podatki:
        rows.append(naziv+r" & -- & -- & -- & -- & -- & -- & -- \\")
        checks.append(naziv+r" & -- & -- & -- & -- & -- \\")
        continue
    J=podatki[ime]["Jacobi"]; G=podatki[ime]["Gauss-Seidel"]
    itj,itg=int(J["iteracije"]),int(G["iteracije"])
    tj,tg=float(J["cas_s"]),float(G["cas_s"])
    rows.append(" & ".join([naziv,n(J["N"]),n(itj),cas(tj),n(itg),cas(tg),
                              f(itj/itg,3),f(tj/tg,3)])+r" \\")
    cJ=kontrole.get((ime,"Jacobi"),{}); cG=kontrole.get((ime,"Gauss-Seidel"),{})
    checks.append(" & ".join([naziv,f(J["max_razlika"],3),
        f(cJ.get("napaka_MATLAB"),3),f(cG.get("napaka_MATLAB"),3),
        f(J["ostanek"],3),f(G["ostanek"],3)])+r" \\")
    primerjave.append({"mreza":ime,"iteracije_J_G":itj/itg,"cas_J_G":tj/tg,
                      "iteracije_J_relativno_osnovna":itj/int(podatki[imena[1]]["Jacobi"]["iteracije"]),
                      "iteracije_G_relativno_osnovna":itg/int(podatki[imena[1]]["Gauss-Seidel"]["iteracije"]),
                      "cas_J_relativno_osnovna":tj/float(podatki[imena[1]]["Jacobi"]["cas_s"]),
                      "cas_G_relativno_osnovna":tg/float(podatki[imena[1]]["Gauss-Seidel"]["cas_s"])})
if primerjave:
    with (rez/"meritve"/"primerjava.csv").open("w",newline="",encoding="utf-8") as fp:
        w=csv.DictWriter(fp,fieldnames=primerjave[0]); w.writeheader(); w.writerows(primerjave)
zJ=kontrole[(imena[0],"Jacobi")]; zG=kontrole[(imena[0],"Gauss-Seidel")]
osJ=kontrole[(imena[1],"Jacobi")]; osG=kontrole[(imena[1],"Gauss-Seidel")]
naj=primerjave[-1]; najime=naj["mreza"]; najnaziv=nazivi[imena.index(najime)]
najJ=kontrole.get((najime,"Jacobi"),{})
najG=kontrole.get((najime,"Gauss-Seidel"),{})
maxbal=max(x["relativna_bilanca"] for x in kontrole.values() if x["relativna_bilanca"] is not None)
maxmatJ=max(x["napaka_MATLAB"] for x in kontrole.values() if x["metoda"]=="Jacobi" and x["napaka_MATLAB"] is not None)
maxmatG=max(x["napaka_MATLAB"] for x in kontrole.values() if x["metoda"]=="Gauss-Seidel" and x["napaka_MATLAB"] is not None)
ratios=[p["iteracije_J_G"] for p in primerjave]
timeratios=[p["cas_J_G"] for p in primerjave]
s=""
s+=makro("MeritveVrstice","\n".join(rows))
s+=makro("KontroleVrstice","\n".join(checks))
for key,val in {
    "ZgledJit":n(zJ["iteracije"]),"ZgledGit":n(zG["iteracije"]),
    "ZgledJerr":f(zJ["napaka_uradna"],4),"ZgledGerr":f(zG["napaka_uradna"],4),
    "ZgledJmat":f(zJ["napaka_MATLAB"],3),"ZgledGmat":f(zG["napaka_MATLAB"],3),
    "RazmerjeItMin":f(min(ratios),3),"RazmerjeItMax":f(max(ratios),3),
    "RazmerjeCasMin":f(min(timeratios),3),"RazmerjeCasMax":f(max(timeratios),3),
    "NajMreza":najnaziv,"NajIterJ":f(naj["iteracije_J_relativno_osnovna"],3),
    "NajIterG":f(naj["iteracije_G_relativno_osnovna"],3),
    "NajCasJ":f(naj["cas_J_relativno_osnovna"],3),
    "NajCasG":f(naj["cas_G_relativno_osnovna"],3),
    "NajRazlika":f(najJ.get("max_razlika"),3),
    "OsRazlika":f(osJ["max_razlika"],3),
    "MaxMatJ":f(maxmatJ,3),"MaxMatG":f(maxmatG,3),
    "MaxBilanca":f(maxbal,3),"OsTmax":f(osG["Tmax"],6),
    "OsTmin":f(osG["Tmin"],6),"OsXmax":f(osG["x_Tmax_m"]*1000,4),
    "OsYmax":f(osG["y_Tmax_m"]*1000,4),
    "NajTmax":f(najG.get("Tmax"),6),"NajTmin":f(najG.get("Tmin"),6),
}.items():
    s+=makro(key,val)
s+=makro("StatusIzracuna", "Vseh pet primerov je uspešno rešenih in preverjenih." if len(podatki)==len(imena) and all((ime,"Jacobi") in kontrole for ime in imena) else "Meritve še niso popolne; manjkajoče vrednosti so označene z --. Poročilo pred oddajo dopolnite.")
(out/"podatki.tex").write_text(s,encoding="utf-8")
zip_path=root/"porocilo/porocilo_faza2_overleaf.zip"
with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as z:
    for p in sorted(out.rglob("*")):
        if p.is_file():
            z.write(p,p.relative_to(out))
print("Overleaf:",zip_path)
print("Primerov:",len(podatki),"od",len(imena))

