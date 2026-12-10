"""Trace the QDW logo PNGs into outline polygons (JSON) for cad/knee_pads.py.
Run from cad/logos:  python3 ../../tools/trace_logos.py qdw_text.png qdw_tree.png 1.2
then rename logos.json -> qdw_logos.json. Needs opencv-python-headless."""
import cv2, numpy as np, json, sys
def trace(path, up=8, eps=0.6):
    im=cv2.imread(path,cv2.IMREAD_GRAYSCALE)
    big=cv2.resize(im,None,fx=up,fy=up,interpolation=cv2.INTER_CUBIC)
    big=cv2.GaussianBlur(big,(0,0),up*0.35)
    _,m=cv2.threshold(big,110,255,cv2.THRESH_BINARY_INV)
    cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    shapes=[]
    for i,c in enumerate(cs):
        if h[0][i][3]!=-1 or cv2.contourArea(c)<up*up*1.5: continue
        outer=cv2.approxPolyDP(c,eps*up/2,True)[:,0,:]/up
        holes=[]; j=h[0][i][2]
        while j!=-1:
            if cv2.contourArea(cs[j])>up*up*0.8: holes.append((cv2.approxPolyDP(cs[j],eps*up/4,True)[:,0,:]/up).tolist())
            j=h[0][j][0]
        shapes.append(dict(outer=outer.tolist(),holes=holes))
    allp=np.concatenate([np.array(s['outer']) for s in shapes])
    x0,y0=allp.min(0); x1,y1=allp.max(0)
    for s in shapes:   # px -> unit box, y up, origin at centre
        f=lambda P:[[(x-(x0+x1)/2),((y0+y1)/2-y)] for x,y in P]
        s['outer']=f(s['outer']); s['holes']=[f(H) for H in s['holes']]
    return dict(w_px=float(x1-x0),h_px=float(y1-y0),shapes=shapes)
out={'text':trace(sys.argv[1]),'tree':trace(sys.argv[2],eps=float(sys.argv[3]))}
for k,v in out.items(): print(k,'%.1f x %.1f px'%(v['w_px'],v['h_px']),len(v['shapes']),'shapes',sum(len(s['holes']) for s in v['shapes']),'holes')
json.dump(out,open('logos.json','w'))
