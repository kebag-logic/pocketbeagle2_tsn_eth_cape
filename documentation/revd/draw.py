import json,sys
d=json.load(open('plan.json'))
x0,y0,x1,y1=[float(v) for v in sys.argv[2:6]]; S=float(sys.argv[6])
col={'RX_CLK':'#d00','RX_CTL':'#e80','RD0':'#06c','RD1':'#0a6','RD2':'#909','RD3':'#555','TX_CLK':'#d0a','TX_CTL':'#850','TD0':'#08a','TD1':'#4a0','TD2':'#a4c','TD3':'#333'}
o=['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%f %f %f %f">'%((x1-x0)*S,(y1-y0)*S,x0,y0,x1-x0,y1-y0),'<rect x="%f" y="%f" width="%f" height="%f" fill="white"/>'%(x0,y0,x1-x0,y1-y0)]
# plane void & jack body
o.append('<polygon points="186.95,110.8 186.95,91.2 190.76,91.2 190.76,93.64 203.9,93.64 203.9,98.9 206.2,98.9 206.2,105.12 207.85,105.12 207.85,110.8" fill="#eee" stroke="#aaa" stroke-width="0.05"/>')
o.append('<rect x="188.42" y="93.55" width="16.28" height="21.5" fill="none" stroke="#888" stroke-width="0.08" stroke-dasharray="0.3 0.2"/>')
o.append('<rect x="178.9576" y="55" width="35.2924" height="55.27" rx="10.25" fill="none" stroke="#000" stroke-width="0.1"/>')
for n,net,lay,sh,x,y,w,h in d['objs']:
    f='#fc6' if 'F' in lay else '#9cf'
    if sh=='c': o.append('<circle cx="%f" cy="%f" r="%f" fill="%s" stroke="#000" stroke-width="0.02"/>'%(x,y,w/2,f))
    else: o.append('<rect x="%f" y="%f" width="%f" height="%f" fill="%s" stroke="#000" stroke-width="0.02" opacity="0.8"/>'%(x-w/2,y-h/2,w,h,f))
    if w>0.6 and S>=40: o.append('<text x="%f" y="%f" font-size="0.22" text-anchor="middle">%s</text>'%(x,y+0.08,n.replace('U2.','')))
for n,net,lay,pl in d['lanes']:
    c=col.get(net,'#000' if not net.startswith('phy_') else '#a50')
    o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="0.15" %s stroke-linejoin="round"/>'%(' '.join('%f,%f'%tuple(p) for p in pl),c,'stroke-dasharray="0.4 0.2"' if lay=='B' else ''))
    m=pl[len(pl)//2]
    if S>=25: o.append('<text x="%f" y="%f" font-size="0.35" fill="%s">%s</text>'%(m[0]+0.1,m[1]-0.1,c,net))
o.append('</svg>'); open(sys.argv[1],'w').write('\n'.join(o))
