"""Zazeni IZ MAPE faza2 s ParaView pvpython:
pvpython izvozi_paraview.py
Ustvari tri PNG v rezultati/slike in kopije v porocilo/overleaf/slike.
"""
from pathlib import Path
import shutil
from paraview.simple import (LegacyVTKReader, Calculator, Show, Hide,
    GetActiveViewOrCreate, ColorBy, GetColorTransferFunction, GetScalarBar,
    SaveScreenshot, Render, _DisableFirstRenderCameraReset)
from paraview import servermanager
_DisableFirstRenderCameraReset()
root=Path(__file__).resolve().parent
src=LegacyVTKReader(FileNames=[str(root/"rezultati/vtk/lopatica_mreza.vtk")])
src.UpdatePipeline()
calc=Calculator(Input=src); calc.ResultArrayName="Razlika"
calc.Function="T_GS-T_Jacobi"; calc.UpdatePipeline()
view=GetActiveViewOrCreate("RenderView")
view.ViewSize=[1500,650]
view.UseColorPaletteForBackground=0
view.Background=[1,1,1]
view.OrientationAxesVisibility=0
view.CameraParallelProjection=1
# Meje geometrije iz VTK, koordinate v m.
xmin,xmax,ymin,ymax,zmin,zmax=src.GetDataInformation().GetBounds()
cx,cy=(xmin+xmax)/2,(ymin+ymax)/2
view.CameraPosition=[cx,cy,1]; view.CameraFocalPoint=[cx,cy,0]
view.CameraViewUp=[0,1,0]; view.CameraParallelScale=max((ymax-ymin)/2,(xmax-xmin)/2/(1500/650))*1.28
# Enaka skala obeh temperatur; skala razlike simetricna okoli 0.
data=servermanager.Fetch(src)
j=data.GetPointData().GetArray("T_Jacobi").GetRange()
g=data.GetPointData().GetArray("T_GS").GetRange()
lo,hi=min(j[0],g[0]),max(j[1],g[1])
rr=servermanager.Fetch(calc).GetPointData().GetArray("Razlika").GetRange()
d=max(abs(rr[0]),abs(rr[1]),1e-15)
out=root/"rezultati/slike"; out.mkdir(parents=True,exist_ok=True)
report=root/"porocilo/overleaf/slike"; report.mkdir(parents=True,exist_ok=True)
for input_,field,title,filename,limits,preset in [
    (src,"T_GS","T GS [deg C]","paraview_GS.png",(lo,hi),"Cool to Warm (Extended)"),
    (src,"T_Jacobi","T Jacobi [deg C]","paraview_Jacobi.png",(lo,hi),"Cool to Warm (Extended)"),
    (calc,"Razlika","T GS - T Jacobi [K]","paraview_razlika.png",(-d,d),"Cool to Warm (Extended)")]:
    Hide(src,view); Hide(calc,view)
    disp=Show(input_,view); disp.Representation="Surface"
    ColorBy(disp,("POINTS",field))
    lut=GetColorTransferFunction(field); lut.ApplyPreset(preset,True)
    lut.RescaleTransferFunction(*limits)
    for fld in ("T_GS","T_Jacobi","Razlika"):
        bar=GetScalarBar(GetColorTransferFunction(fld),view)
        bar.Visibility=0
    disp.SetScalarBarVisibility(view,True)
    bar=GetScalarBar(lut,view)
    bar.Title=title; bar.ComponentTitle=""
    bar.TitleColor=[0,0,0]; bar.LabelColor=[0,0,0]
    bar.WindowLocation="Lower Center"; bar.Orientation="Horizontal"; bar.ScalarBarLength=0.55
    Render(view)
    SaveScreenshot(str(out/filename),view,ImageResolution=[1500,650])
    shutil.copy2(out/filename,report/filename)
    print("Saved",out/filename)

