"""Reproduce control selection and screen Gaia neighbours without orbital senses."""
from audit_counts import read,index,out,components,edge

import math
import csv
import numpy as np

def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def controls():
    parent=index(read('strict_parent'))
    control=index(read('control')+read('control_supp'))
    assert len(parent)==4163 and parent.keys()<=control.keys()
    assert all(r['model_type']=='K1A0' for r in parent.values())
    selected=[control[k] for k in sorted(parent) if 300<=float(control[k]['period'])<=3000
              and float(control[k]['parallax'])>=5]
    print('Strict parent and matched control',len(parent),len(selected))
    save('control_matched',selected)

def separation(h,ra,dec):
    # Haversine with input coordinates in degrees, output in arcseconds.
    d=np.radians(dec)
    lat=math.radians(float(h['dec_orbit']))
    x=np.sin((d-lat)/2)**2+np.cos(lat)*np.cos(d)*np.sin(np.radians(ra-float(h['ra_orbit']))/2)**2
    return 7200*np.degrees(np.arcsin(np.sqrt(np.clip(x,0,1))))

def screen(h,g,theta):
    # El-Badry, Rix & Heintz 2021, eqs. 2-6. Scalar PM only.
    p=float(h['parallax_orbit'])
    pg=float(g['parallax'])
    err=float(g['parallax_error'])
    z=abs(pg-p)/math.hypot(err,float(h['parallax_error_orbit']))
    dx,dy=[float(g[k])-float(h[k+'_orbit']) for k in ('pmra','pmdec')]
    sx,sy=[math.hypot(float(g[k+'_error']),float(h[k+'_error_orbit'])) for k in ('pmra','pmdec')]
    mu=math.hypot(dx,dy)
    sigma=math.hypot(dx*sx,dy*sy)/mu if mu else max(sx,sy)
    limit=.44*p**1.5/math.sqrt(theta)+2*sigma
    return dict(host=h['source_id'],other=g['source_id'],arcsec=theta,au=theta*1000/p,
                quality=bool(pg>1 and 0<err<min(2,pg/5) and g['phot_g_mean_mag']),
                parallax_sigma=z,parallax_ok=bool(z<(6 if theta<4 else 3)),
                delta_pm=mu,pm_sigma=sigma,pm_limit=limit,pm_ok=bool(mu<=limit),ruwe=g['ruwe'])

def passes(r):
    return r['quality'] and r['parallax_ok'] and r['pm_ok']

def recover(gold):
    sources=index(read('missing_sources'))
    rows=[]
    for link in read('screen'):
        if link['status']!='unclassified' or link['other'] not in sources:
            continue
        h=gold[link['host']]
        g=sources[link['other']]
        rows.append(screen(h,g,separation(h,float(g['ra']),float(g['dec']))))
    save('missing_screen',rows)
    print('Recovered, passing, inside primary geometry',len(rows),sum(map(passes,rows)),
          sum(passes(r) and r['arcsec']>2 and r['au']<700 for r in rows))

def wide(hosts):
    excluded={edge(r['host'],r['other']) for r in read('screen') if r['status']!='unclassified'}
    results=[]
    checked=0
    for i in [0,*range(100,len(hosts),250)]:
        batch=hosts[i:i+(100 if i==0 else 250)]
        stars=read('cones_'+str(i))
        ids=index(stars)
        ra,dec=[np.array([float(g[k]) for g in stars]) for k in ('ra','dec')]
        for h in batch:
            if h['parallax']:
                assert h['source_id'] in ids, (i,h['source_id'])
                checked+=1
            theta=separation(h,ra,dec)
            for j in np.flatnonzero((theta>=4)&(theta<=3*float(h['parallax_orbit']))):
                g=stars[j]
                if h['source_id']==g['source_id'] or edge(h['source_id'],g['source_id']) in excluded:
                    continue
                results.append(screen(h,g,theta[j]))
    print('Hosts and self matches',len(hosts),checked)
    selected=[r for r in results if passes(r)]
    print('Wide rows, quality, plus parallax, plus motion',len(results),sum(r['quality'] for r in results),
          sum(r['quality'] and r['parallax_ok'] for r in results),len(selected))
    assert len(selected)==len({(r['host'],r['other']) for r in selected})
    save('wide_candidates',selected)
    combined=[dict(host=r['host'],other=r['other'],channel='resolved',arcsec=float(r['mas'])/1000,au=float(r['projected_au'])) for r in read('screen') if r['geometry_pass']=='True']
    combined.extend(dict(host=r['host'],other=r['other'],channel='wide',arcsec=r['arcsec'],au=r['au']) for r in selected if r['au']<700)
    save('primary_candidates',sorted(combined,key=lambda r:(r['host'],r['au'])))
    close=read('screen')
    for primary in (True,False):
        a=[(r['host'],r['other']) for r in selected if not primary or r['au']<700]
        b=[(r['host'],r['other']) for r in close if r['status']=='resolved' and (not primary or r['geometry_pass']=='True')]
        print('Primary' if primary else 'All','wide pairs, wide hosts, combined hosts, combined components',
              len(a),len(set(x for x,y in a)),len(set(x for x,y in a+b)),components(a+b))

if __name__=='__main__':
    with open('gold_master.csv') as f:
        hosts=list(csv.DictReader(f))
    controls()
    recover(index(hosts))
    wide(hosts)

