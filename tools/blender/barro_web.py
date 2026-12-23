"""El charco de «patinando» se queda solo con su orilla: la hierba de alrededor coge el color del jardín y el agua no se quema.
Uso: python tools/blender/barro_web.py <barro_fondo.png|webp> <carpeta escenas>   (después de entorno_web.py, que deja ahí siega_alto)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

E=Path(sys.argv[2]); im=Image.open(sys.argv[1]).convert('RGBA'); W,H=im.size
a=np.asarray(im,float)/255; g=np.asarray(Image.open(E/'siega_alto.webp').convert('RGB').resize((W,H)),float)/255
y,x=np.mgrid[0:H,0:W]; cx,cy=462/760*W,296/507*H
e=lambda rx,ry,dy=0: np.sqrt(((x-cx)/(rx/760*W))**2+((y-cy-dy/507*H)/(ry/507*H))**2)
rgb=a[...,:3].copy(); lum=rgb@[.3,.59,.11]
verde=np.clip((rgb[...,1]-rgb[...,0])*14+.15,0,1); agua=np.clip((1.03-e(226,42))*12,0,1)*(1-verde*.75)
# hierba: el color medio del jardín a su altura, con la textura de aquí
fila=np.clip(y,int(.45*H),int(.7*H)); media=np.stack([g[...,k].mean(1)[fila] for k in range(3)],-1); ml=media@[.3,.59,.11]
suave=np.asarray(Image.fromarray((np.clip(lum,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)),float)/255
hierba=media*np.clip(lum/np.maximum(suave,.02),.35,1.9)[...,None]*np.clip(.55+.45*(e(226,42)-1)/.3,.5,1)[...,None]   # más oscura cuanto más cerca del barro
barro=np.where(lum[...,None]>.42,rgb*((.42+(lum-.42)*.28)/np.maximum(lum,.01))[...,None],rgb); barro=barro*np.array([1.0,.86,.70])
out=hierba*(1-agua[...,None])+barro*agua[...,None]
al=a[...,3]*np.clip((1.34-e(222,44,-6))/.26,0,1); al=al*al*(3-2*al)
r=Image.fromarray((np.dstack([np.clip(out,0,1),al])*255).astype('uint8'))
r.save(E/'barro_fondo.webp','WEBP',quality=82,method=6)
