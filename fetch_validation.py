"""Matched offset sky fields and independent checks of close-pair motion."""
import csv
from cones import run, ThreadPoolExecutor
from gaia_pairs import ids,queries,fetch

def shifted(h):
    dec=float(h["dec_orbit"])
    step=.5 if int(h["source_id"])//128%2 else -.5
    return dict(h,dec_orbit=dec+(step if abs(dec+step)<90 else -step))

def batches():
    with open("gold_master.csv") as f:
        hosts=[shifted(h) for h in csv.DictReader(f)]
    return [(f"field_{i}",hosts[i:i+200]) for i in range(0,len(hosts),200)]

if __name__=="__main__":
    jobs=[]
    for suffix in ("","_supp"):
        for col in ("source_id","source_id_secondary"):
            name="motion"+suffix+"_"+col
            queries[name]=f"""SELECT source_id,source_id_secondary,solution_type,separation,
parallax,parallax_error,pmra_primary,pmdec_primary,pmra_diff,pmdec_diff,
pmra_primary_error,pmdec_primary_error,pmra_diff_error,pmdec_diff_error,physical_flags
FROM gaiadr4.nss_resolved_pair{suffix} WHERE {col} IN ({ids})"""
            jobs.append(name)
    with ThreadPoolExecutor(3) as pool:
        motion=[pool.submit(fetch,j) for j in jobs]
        list(pool.map(run,batches()))
        if not all(task.result() for task in motion):
            raise RuntimeError("Incomplete pair extracts")
