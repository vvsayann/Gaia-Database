from audit_counts import read
from gaia_first_counts import queries,fetch
ids=sorted({r["other"] for r in read("screen") if r["status"]=="unclassified"})
assert all(k.isdigit() for k in ids)
queries["missing_sources"]=f"""SELECT source_id,ra,dec,parallax,parallax_error,
pmra,pmdec,pmra_error,pmdec_error,ruwe,phot_g_mean_mag
FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids)})"""
if __name__=="__main__":
    raise SystemExit(int(not fetch("missing_sources")))
