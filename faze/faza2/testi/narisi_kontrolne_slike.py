"""Kontrolni izris VTK v matplotlib; to NISO slike iz ParaView."""
from pathlib import Path
import numpy as np
import pyvista as pv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as tri
import shutil

root=Path(__file__).resolve().parents[1]
m=pv.read(root/"rezultati/vtk/lopatica_mreza.vtk")
xy=m.points[:,:2]*1000
c=m.cells.reshape(-1,5)[:,1:]
tr=tri.Triangulation(*xy.T,np.vstack((c[:,[0,1,2]],c[:,[0,2,3]])))
J=m.point_data["T_Jacobi"]; G=m.point_data["T_GS"]; D=G-J
lo=min(J.min(),G.min()); hi=max(J.max(),G.max())
dm=np.max(np.abs(D))
out=root/"rezultati/slike"; out.mkdir(parents=True,exist_ok=True)
rep=root/"porocilo/overleaf/slike"; rep.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False})
for T,title,label,cmap,vmin,vmax,name in [
    (G,"Gauss-Seidel","Temperatura [°C]","turbo",lo,hi,"kontrola_GS.png"),
    (J,"Jacobi","Temperatura [°C]","turbo",lo,hi,"kontrola_Jacobi.png"),
    (D,"Razlika: Gauss-Seidel − Jacobi","Razlika [K]","RdBu_r",-dm,dm,"kontrola_razlika.png")]:
    fig,ax=plt.subplots(figsize=(7.1,3.0),layout="constrained")
    im=ax.tripcolor(tr,T,shading="gouraud",cmap=cmap,vmin=vmin,vmax=vmax)
    ax.set_aspect("equal"); ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm]"); ax.set_title(title,loc="left",weight="bold")
    cb=fig.colorbar(im,ax=ax,pad=.02,shrink=.86); cb.set_label(label)
    ax.set_xlim(xy[:,0].min()-.5,xy[:,0].max()+.5); ax.set_ylim(xy[:,1].min()-.5,xy[:,1].max()+.5)
    fig.savefig(out/name,dpi=240,facecolor="white"); plt.close(fig)
    shutil.copy2(out/name,rep/name)
    print(out/name)


