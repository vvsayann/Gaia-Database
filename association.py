"""Blind candidate checks. Never combine outer positions with motion directions."""
import csv
import math
from collections import Counter, defaultdict

import numpy as np
from audit_counts import read, index, edge, components, out
from screen_wide import screen, passes, separation, save
from fetch_validation import batches

def upper95(n,alpha=.05):
    """One-sided exact Poisson upper limit on the expected number of events."""
    lo,hi=0.,10.*(n+1)
    for _ in range(60):
        m=(lo+hi)/2
        term=total=math.exp(-m)
        for j in range(1,n+1):
            term*=m/j
            total+=term
        if total>alpha:
            lo=m
        else:
            hi=m
    return hi

def field_data():
    centers=[]
    controls=[]
    seen=set()
    for label,batch in batches():
        stars=read('cones_'+label)
        index(stars)
        ra,dec=[np.array([float(g[k]) for g in stars]) for k in ('ra','dec')]
        for h in batch:
            radius=3*float(h['parallax_orbit'])
            theta=separation(h,ra,dec)
            group=[]
            for j in np.flatnonzero(theta<=radius):
                g=stars[j]
                assert g['source_id'] not in seen, 'Overlapping control fields'
                seen.add(g['source_id'])
                # Compress field radius to reproduce the primary search area.
                t=theta[j]*700/3000
                r=screen(h,g,t)
                if r['quality']:
                    group.append(g)
                if t>2:
                    controls.append(dict(r,pass_screen=passes(r)))
            centers.append((h,radius,group))
    assert len(centers)==1800
    print('Offset stars / primary annulus / quality / +parallax / +motion',
          len(seen),len(controls),sum(r['quality'] for r in controls),
          sum(r['quality'] and r['parallax_ok'] for r in controls),
          sum(r['pass_screen'] for r in controls))
    save('field_matches',[r for r in controls if r['quality']])
    return centers

def local_background(h,theta,centers,dist,n):
    # Use the widest acceptance envelope in each angular band. This estimates
    # field intrusion, not P(unrelated | detected companion).
    order=np.argsort(dist)[:n]
    area=sum(centers[i][1]**2 for i in order)
    stars=[g for i in order for g in centers[i][2]]
    mean=upper=0.
    for inner,outer in [(2,min(4,theta)),(4,theta)]:
        if outer<=inner:
            continue
        count=sum(passes(screen(h,g,inner)) for g in stars)
        fraction=(outer**2-inner**2)/area
        mean+=fraction*count
        upper+=fraction*upper95(count,.025 if theta>4 else .05)
    return -math.expm1(-mean),-math.expm1(-upper),float(dist[order[-1]]/3600)

def motion_check(h,g,m):
    # Only linear solutions supply this cross-check. No signed residuals saved.
    if m['solution_type']!='ResolvedPairLinear':
        return ''
    host_first=m['source_id']==h['source_id']
    delta=[]
    for k in ('pmra','pmdec'):
        other=float(m[k+'_primary'])+(float(m[k+'_diff']) if host_first else 0)
        delta.append(other-float(g[k]))
    return math.hypot(*delta)

def validate(gold,centers=None):
    stars={}
    for p in out.glob('cones_[0-9]*.csv'):
        for g in read(p.stem):
            assert stars.setdefault(g['source_id'],g)==g
    models=defaultdict(list)
    for path in sorted(out.glob('motion*.csv')):
        for m in read(path.stem):
            models[edge(m['source_id'],m['source_id_secondary'])].append(m)
    optical={edge(r['host'],r['other']) for r in read('screen') if r['status']=='optical'}
    veto=[]
    for r in read('screen'):
        if r['status']!='optical':
            continue
        h=gold[r['host']]
        g=stars[r['other']]
        t=separation(h,float(g['ra']),float(g['dec']))
        v=screen(h,g,t)
        veto.append(dict(v,kinematic=passes(v)))
    print('Optical controls / pass quality / +parallax / +motion',len(veto),
          sum(v['quality'] for v in veto),sum(v['quality'] and v['parallax_ok'] for v in veto),
          sum(v['kinematic'] for v in veto))
    save('optical_validation',veto)
    pairs=[(r['host'],r['other'],'resolved',float(r['mas'])/1000) for r in read('screen') if r['status']=='resolved']
    pairs.extend((r['host'],r['other'],'wide',float(r['arcsec'])) for r in read('wide_candidates'))
    assert len(pairs)==len(set(edge(a,b) for a,b,_,_ in pairs))==271
    if centers:
        ra,dec=[np.array([float(h[k]) for h,_,_ in centers]) for k in ('ra_orbit','dec_orbit')]
    absent={b for _,b,_,_ in pairs if b not in stars}
    lookup=index(read('resolved_missing'))
    assert lookup.keys()<=absent and all(not r['parallax'] for r in lookup.values())
    print('No single-star parallax / no source',len(lookup),len(absent-lookup.keys()))
    rows=[]
    for host,other,channel,t in sorted(pairs):
        h=gold[host]
        k=edge(host,other)
        assert k not in optical
        ms=models.get(k,[])
        if channel=='resolved':
            assert ms and min(abs(float(m['separation'])/1000-t) for m in ms)<1e-7
        au=t*1000/float(h['parallax_orbit'])
        primary=t>2 and au<700
        row=dict(host=host,other=other,channel=channel,arcsec=t,au=au,primary=primary,
                 model='|'.join(m['solution_type'] for m in ms),kinematic=False,
                 reason='no_parallax' if other in lookup else 'no_source',position_offset_mas='',parallax_z='',delta_pm='',
                 pm_limit='',linear_pm_discrepancy='',min_mass_solar='',ruwe='',ruwe_ok=False,
                 field_estimate='',field_upper_10='',field_upper_25='',field_upper_50='',field_upper_100='',
                 field_radius_50_deg='',shortlist=False)
        if other in stars:
            g=stars[other]
            actual=separation(h,float(g['ra']),float(g['dec']))
            r=screen(h,g,t)
            assert abs(actual-t)<.05 and (channel!='wide' or passes(r))
            diff=[motion_check(h,g,m) for m in ms if m['solution_type']=='ResolvedPairLinear']
            speed=4.74047*r['delta_pm']/float(h['parallax_orbit'])
            # Minimum total mass required to bind the projected motion.
            minimum=au*(speed/42.1219)**2
            failures=[name for name in ('quality','parallax_ok','pm_ok') if not r[name]]
            row.update(kinematic=passes(r),reason=','.join(failures) or 'pass',
                       position_offset_mas=abs(actual-t)*1000,parallax_z=r['parallax_sigma'],
                       delta_pm=r['delta_pm'],pm_limit=r['pm_limit'],
                       linear_pm_discrepancy=diff[0] if diff else '',min_mass_solar=minimum,
                       ruwe=g['ruwe'],ruwe_ok=bool(g['ruwe'] and float(g['ruwe'])<=1.4))
            if centers and primary and passes(r):
                d=separation(h,ra,dec)
                for n in (10,25,50,100):
                    est,upper,radius=local_background(h,t,centers,d,n)
                    row['field_upper_'+str(n)]=upper
                    if n==50:
                        row.update(field_estimate=est,field_radius_50_deg=radius)
                row['shortlist']=row['field_upper_50']<.01 and minimum<2 and row['ruwe_ok']
        rows.append(row)
    primary=[r for r in rows if r['primary']]
    assert {(r['host'],r['other']) for r in primary}=={(r['host'],r['other']) for r in read('primary_candidates')}
    for subset in (rows,primary):
        print('Candidates',len(subset),Counter(r['reason'] for r in subset))
        good=[r for r in subset if r['kinematic']]
        print('Kinematic pairs / hosts / channels',len(good),len({r['host'] for r in good}),Counter(r['channel'] for r in good))
        print('Mass < 1,2,3 / RUWE <=1.4',*[sum(r['min_mass_solar']<m for r in good) for m in (1,2,3)],sum(r['ruwe_ok'] for r in good))
        residual=[r['linear_pm_discrepancy'] for r in good if r['linear_pm_discrepancy']!='']
        print('Linear n, median / max discrepancy',len(residual),np.median(residual),max(residual))
    if centers:
        for r in rows:
            r['stable_screen']=r['shortlist'] and all(r['field_upper_'+str(n)]<.01 for n in (10,25,50,100))
        save('association_audit',rows)
        # Re-run on passing synthetic matches without using their own control field.
        for control in read('field_matches'):
            if control['pass_screen']!='True':
                continue
            h=gold[control['host']]
            rest=[c for c in centers if c[0]['source_id']!=control['host']]
            lon,lat=[np.array([s[k] for s in (c[0] for c in rest)],dtype=float) for k in ('ra_orbit','dec_orbit')]
            dist=separation(h,lon,lat)
            t=float(control['arcsec'])
            print('Held-out synthetic match upper limits',*[local_background(h,t,rest,dist,n)[1] for n in (10,25,50,100)])
        
        print('Field radius degrees 50th nearest, min/median/max',np.percentile([r['field_radius_50_deg'] for r in good],[0,50,100]))
        print('Filtered by mass and RUWE',sum(r['ruwe_ok'] and r['min_mass_solar']<2 for r in good))
        print('Primary shortlist models',Counter(r['model'] or 'wide' for r in good if r['shortlist']))
        for n in (10,25,50,100):
            print('Field size',n,'below 0.1%,1%,5%',*[sum(r['field_upper_'+str(n)]<cut for r in good) for cut in (.001,.01,.05)])
        shortlist=[r for r in primary if r['shortlist']]
        nearest={}
        for r in sorted(shortlist,key=lambda r:r['au']):
            nearest.setdefault(r['host'],r)
        assert components([(r['host'],r['other']) for r in shortlist])==len(nearest)
        print('Shortlist pairs / hosts / host channels',len(shortlist),len(nearest),Counter(r['channel'] for r in nearest.values()))
        save('association_shortlist',list(nearest.values()))
        stable=[r for r in nearest.values() if r['stable_screen']]
        print('Stable across background sizes',len(stable),Counter(r['channel'] for r in stable))
        save('association_stable',stable)

if __name__=='__main__':
    with open('gold_master.csv') as f:
        validate(index(list(csv.DictReader(f))),field_data())
