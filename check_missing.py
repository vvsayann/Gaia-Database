from gaia_first_counts import queries,fetch
from audit_counts import read,out
ids={r['source_id'] for p in out.glob('cones_[0-9]*.csv') for r in read(p.stem)}
missing=sorted({r['other'] for r in read('screen') if r['status']=='resolved'}-ids)
assert all(k.isdigit() for k in missing)
queries['resolved_missing']=f"""SELECT source_id,parallax,pmra,pmdec,ruwe,phot_g_mean_mag
FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(missing)})"""
if __name__=='__main__' and missing:
    raise SystemExit(int(not fetch('resolved_missing')))
