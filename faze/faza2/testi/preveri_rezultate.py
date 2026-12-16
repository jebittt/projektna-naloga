"""Neodvisno preverjanje izvoza in racunskih rezultatov (ni del C++ meritev).
Odvisnosti: numpy, scipy, pyvista (VTK).
"""
from pathlib import Path
import argparse
import csv
import json
import numpy as np
from scipy.io import loadmat
from scipy.sparse import csr_matrix
import pyvista as pv

FAZA2 = Path(__file__).resolve().parents[1]
FAZA1 = FAZA2.parent / "faza1"
IMENA = ["primer_predloga_projekt", "lopatica_mreza", "lopatica_mreza_r1",
         "lopatica_mreza_r2", "lopatica_mreza_r3"]
REF = np.array([50,100,100,100,50,118.7445,156.2274,199.9064,
                50,168.7508,206.2586,200.0561,50,300,300,300])

def preberi_ascii(pot):
    with pot.open(encoding="utf-8-sig") as f:
        lines = (s.strip() for s in f if s.strip())
        N = int(next(lines).split()[1])
        xy = np.empty((N,2))
        for _ in range(N):
            i, s = next(lines).split(";")
            xy[int(i)] = [float(t) for t in s.split(",")]
        M = int(next(lines).split()[1])
        cel = np.empty((M,4),dtype=np.int64)
        for _ in range(M):
            i,s = next(lines).split(";")
            cel[int(i)] = [int(t) for t in s.split(",")]
        K = int(next(lines).split()[-1])
        bc = []
        for _ in range(K):
            id_tip, tip = next(lines).split(":")
            id = int(id_tip.split()[1])
            tip = tip.strip()
            vrednost = float(next(lines).split(":")[1])
            h = float(next(lines).split(":")[1]) if tip == "prestop" else 0
            ids = np.array([int(next(lines)) for _ in range(int(next(lines)))])
            bc.append((id, tip, vrednost, h, ids))
    return xy, cel, bc

def preberi_csr(pot):
    with pot.open("rb") as f:
        n,nz = np.fromfile(f,"<u8",2).astype(int)
        ptr = np.fromfile(f,"<u8",n+1)
        col = np.fromfile(f,"<u4",nz)
        val = np.fromfile(f,"<f8",nz)
        b = np.fromfile(f,"<f8",n)
        assert not f.read(1)
    A = csr_matrix((val,col,ptr),shape=(n,n))
    assert A.has_canonical_format and np.all(A.diagonal()!=0)
    return A,b

def preberi_geom(pot):
    with pot.open("rb") as f:
        n,m = np.fromfile(f,"<u8",2).astype(int)
        xy = np.fromfile(f,"<f8",2*n).reshape(n,2)
        cel = np.fromfile(f,"<u4",4*m).reshape(m,4)
        assert not f.read(1)
    return xy,cel

def preveri(ime):
    pot=FAZA1/"rezultati"/"binarne_datoteke"
    A,b=preberi_csr(pot/(ime+"_sistem.bin"))
    xy,cel,bc=preberi_ascii(FAZA1/"vhodni_podatki"/(ime+".txt"))
    xy_bin,cel_bin=preberi_geom(pot/(ime+"_geom.bin"))
    np.testing.assert_array_equal(xy,xy_bin)
    np.testing.assert_array_equal(cel,cel_bin)
    # Neodvisno preverjanje skladnosti vseh vrstic A in b z geometrijo:
    # sosedi so robovi celic, notranji koeficienti 1, robni 1 ali 2.
    from scipy.sparse import coo_matrix, diags
    n=len(xy)
    i=cel.ravel(); j=np.roll(cel,-1,axis=1).ravel()
    e=coo_matrix((np.ones(2*len(i)),(np.r_[i,j],np.r_[j,i])),shape=(n,n)).tocsr()
    notranja=np.bincount(i,minlength=n)==4
    skala=np.where(notranja,0.5,1.0)
    d=-np.asarray(e.sum(axis=1)).ravel()*skala
    br=np.zeros(n)
    dx_test=abs(xy[cel[0,3],0]-xy[cel[0,0],0])
    k=1.0 if ime==IMENA[0] else 22.0
    for _,tip,vrednost,h,ids in bc:
        if tip=="temperatura":
            skala[ids]=0
            d[ids]=1
            br[ids]=vrednost
        elif tip=="toplotni tok":
            br[ids]=-2*vrednost*dx_test/k
        else:
            Bi=h*dx_test/k
            d[ids]-=2*Bi
            br[ids]=-2*Bi*vrednost
    Apr=diags(skala)@e+diags(d)
    razlika_A=A-Apr
    assert (not razlika_A.nnz or np.max(np.abs(razlika_A.data))<1e-10)
    np.testing.assert_allclose(b,br,rtol=1e-12,atol=1e-9)
    m=pv.read(FAZA2/"rezultati"/"vtk"/(ime+".vtk"))
    assert m.n_points==len(xy)==A.shape[0] and m.n_cells==len(cel)
    np.testing.assert_array_equal(m.points[:,:2],xy)
    assert np.all(m.points[:,2]==0)
    assert np.all(m.celltypes==9)
    np.testing.assert_array_equal(m.cells.reshape(-1,5)[:,1:],cel)
    assert set(m.point_data.keys())=={"T_GS","T_Jacobi"}
    refpot=FAZA1/"rezultati"/"izpisi"/(ime+"_T.mat")
    Tmat=loadmat(refpot)["T"].ravel() if refpot.exists() else None
    dx=abs(xy[cel[0,3],0]-xy[cel[0,0],0])
    meritve=list(csv.DictReader((FAZA2/"rezultati"/"meritve"/(ime+".csv")).open()))
    out=[]
    J=m.point_data["T_Jacobi"]; G=m.point_data["T_GS"]
    razlika=float(np.max(np.abs(G-J)))
    # Neodvisni prepis uradne enacbe (9) in desne strani.
    if ime==IMENA[0]:
        Aref=np.eye(16)
        for i,js in [(5,[1,4,6,9]),(6,[2,5,7,10]),(9,[5,8,10,13]),(10,[6,9,11,14])]:
            Aref[i,i]=-4
            Aref[i,js]=1
        Aref[7,[3,6,7,11]]=[1,2,-2004,1]
        Aref[11,[7,10,11,15]]=[1,2,-2004,1]
        bref=[50,100,100,100,50,0,0,-400000,50,0,0,-400000,50,300,300,300]
        np.testing.assert_array_equal(A.toarray(),Aref)
        np.testing.assert_array_equal(b,bref)
    for metoda,T in [("Jacobi",J),("Gauss-Seidel",G)]:
        row=next(x for x in meritve if x["metoda"]==metoda)
        assert int(row["konvergiral"])==1 and float(row["max_dT"])<=1e-6
        assert np.all(np.isfinite(T))
        r=float(np.max(np.abs(b-A@T)))
        assert np.isclose(r,float(row["ostanek"]),rtol=1e-4,atol=1e-9)
        assert np.isclose(T.min(),float(row["Tmin"]),rtol=0,atol=1e-10)
        assert np.isclose(T.max(),float(row["Tmax"]),rtol=0,atol=1e-10)
        assert np.isclose(razlika,float(row["max_razlika"]),rtol=0,atol=1e-10)
        if ime==IMENA[0]:
            e=float(np.max(np.abs(T-REF)))
            assert e<=5.2e-5 # uradna tabela je zaokrozena na 4 decimalke
        else:
            assert T.min()>=450 and T.max()<=1200
            e=None
        emat=float(np.max(np.abs(T-Tmat))) if Tmat is not None else None
        if emat is not None:
            assert emat < (1e-5 if ime==IMENA[0] else 0.1)
        q={}
        if ime!=IMENA[0]:
            for id,tip,Tinf,h,ids in bc:
                assert tip=="prestop"
                q[id]=float(h*dx*np.sum(Tinf-T[ids])) # W/m
            assert all(q[i]>0 for i in [1,2,3]) and q[4]<0
            bilanca=abs(sum(q.values()))/sum(abs(x) for x in q.values())
            assert bilanca<1e-3
        else:
            bilanca=None
        imax=int(np.argmax(T))
        out.append(dict(mreza=ime,metoda=metoda,iteracije=int(row["iteracije"]),
                        cas_s=float(row["cas_s"]),max_dT=float(row["max_dT"]),
                        ostanek=r,Tmin=float(T.min()),Tmax=float(T.max()),
                        id_Tmax=imax,x_Tmax_m=float(xy[imax,0]),y_Tmax_m=float(xy[imax,1]),
                        max_razlika=razlika,napaka_uradna=e,napaka_MATLAB=emat,
                        relativna_bilanca=bilanca,toplotni_tokovi_W_m=q))
    return out

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--delno",action="store_true",help="Preveri le ze ustvarjene VTK datoteke.")
    args=parser.parse_args()
    podatki=[]
    for ime in IMENA:
        if args.delno and not (FAZA2/"rezultati"/"vtk"/(ime+".vtk")).exists():
            print(ime,": se ni izracunan"); continue
        podatki.extend(preveri(ime))
        print(ime,": OK - ASCII, binarna geometrija, celoten A in b, VTK, konvergenca, temperature in kontrole")
    mapa=FAZA2/"rezultati"/"testi"; mapa.mkdir(exist_ok=True,parents=True)
    (mapa/"preverjanja.json").write_text(json.dumps(podatki,indent=2),encoding="utf-8")
    fields=[key for key in podatki[0] if key!="toplotni_tokovi_W_m"]
    with (mapa/"preverjanja.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore")
        w.writeheader(); w.writerows(podatki)
    print("Preverjenih",len(podatki),"resitev.")

