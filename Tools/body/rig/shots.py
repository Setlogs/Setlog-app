"""contact sheets: shots.py out.png name[,name..] [--t 0,.25,.5,.75,1] [--yaw 0,90,-90] [--zoom x,y,z,half]; also stand"""
import os,sys,json,base64,argparse
from playwright.sync_api import sync_playwright
import io
from PIL import Image,ImageDraw
a=argparse.ArgumentParser();a.add_argument('out');a.add_argument('names');a.add_argument('--t',default='0,.25,.5,.75,1');a.add_argument('--yaw',default='0,90,-90');a.add_argument('--tilt',type=float,default=6);a.add_argument('--w',type=int,default=380);a.add_argument('--h',type=int,default=420);a.add_argument('--zoom');a=a.parse_args()
JS='''async ([name,ts,yaws,tilt,w,h,zoom])=>{const f=await loadFilm(),m=moves.motions[name],b=moves.build(m),out=[];
const mv=moves.list.find(x=>x.motion===m);const tint=mv?Object.fromEntries([...shares(mv.name)].map(([g,k])=>[g,rgb(k>=1?'#d92d20':k>=.5?'#f07c1f':'#f2c230')])):{};
f.canvas.width=w;f.canvas.height=h;
for(const y of yaws)for(const t of ts){let c=moves.cameraFor(b.points,y,tilt,w/h);if(zoom){c.center=zoom.slice(0,3);c.scale=1/zoom[3]}
f.stage.draw(moves.scene(m,t,b.trail),c,tint);out.push(f.canvas.toDataURL('image/png'))}return out}'''
ts=[float(x) for x in a.t.split(',')];ys=[float(x) for x in a.yaw.split(',')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']);g=b.new_page();g.on('pageerror',lambda e:print('ERR',str(e)[:400]));g.on('console',lambda m:print(m.type,m.text[:300]) if m.type=='error' else 0);g.goto('file://'+os.path.abspath('dev/index.html')+'')
    rows=[]
    for n in a.names.split(','):
        ims=[Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB') for u in g.evaluate(JS,[n,ts,ys,a.tilt,a.w,a.h,[float(x) for x in a.zoom.split(',')] if a.zoom else None])]
        S=Image.new('RGB',(a.w*len(ts),a.h*len(ys)),'white')
        for i,im in enumerate(ims):S.paste(im,((i%len(ts))*a.w,(i//len(ts))*a.h))
        ImageDraw.Draw(S).text((6,4),n,fill='black');rows.append(S)
    O=Image.new('RGB',(rows[0].width,sum(r.height for r in rows)),'white');y=0
    for r in rows:O.paste(r,(0,y));y+=r.height
    O.save(a.out);b.close()
