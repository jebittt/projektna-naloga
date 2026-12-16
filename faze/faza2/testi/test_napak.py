"""Negativni testi C++ bralnikov; zacasne kopije se ne dotaknejo faze1."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import struct
F2=Path(__file__).resolve().parents[1]
F1=F2.parent/"faza1"
name="primer_predloga_projekt"
txt=(F1/"vhodni_podatki"/(name+".txt")).read_text()
bin=(F1/"rezultati"/"binarne_datoteke"/(name+"_sistem.bin")).read_bytes()
exe=F2/"build"/"jedro.exe"
def izvedi(m,b,pricakovana):
    with TemporaryDirectory() as d:
        p=Path(d); a=p/(name+".txt"); s=p/(name+"_sistem.bin")
        a.write_text(m); s.write_bytes(b)
        proc=subprocess.run([str(exe),str(a),str(s),str(p/"out")],capture_output=True,text=True)
        assert proc.returncode==pricakovana,proc.stdout+proc.stderr
        print("OK:",proc.stderr.strip() or "sprejet veljaven vhod")
izvedi(txt.replace("1;1,3","0;1,3",1),bin,1)
izvedi(txt.replace("0;0,4,5,1","0;0,4,99,1",1),bin,1)
izvedi(txt,bin[:-1],1)
izvedi(txt,bin[:16]+struct.pack("<Q",1)+bin[24:],1)
# Veljaven ASCII, vrstice vozlisc premesane in dodatne prazne vrstice.
lines=txt.splitlines(); lines[1],lines[2]=lines[2],lines[1]
izvedi("\n\n".join(lines)+"\n",bin,0)
# Omejitev na eno iteracijo mora vrniti neuspeh in ne ustvariti VTK.
with TemporaryDirectory() as d:
    p=Path(d); a=p/(name+".txt"); s=p/(name+"_sistem.bin")
    a.write_text(txt); s.write_bytes(bin)
    proc=subprocess.run([str(exe),str(a),str(s),str(p/"out"),"1"],capture_output=True,text=True)
    assert proc.returncode==3 and not list((p/"out"/"vtk").glob("*.vtk"))
    print("OK: maxit=1, zaznana nekonvergenca; VTK ni izdelan.")

