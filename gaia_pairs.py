from gaia_first_counts import OUT, queries, fetch, ThreadPoolExecutor
import csv

queries["optical_schema"] = """SELECT table_name,column_name FROM TAP_SCHEMA.columns
WHERE table_name LIKE '%optical%pair%'"""
with (OUT/"multiplicity.csv").open() as f:
    ids = ",".join(r["source_id"] for r in csv.DictReader(f))
for suffix in ("","_supp"):
    for col in ("source_id","source_id_secondary"):
        queries["pair"+suffix+"_"+col] = f"""SELECT source_id,source_id_secondary,
solution_type,separation,separation_au FROM gaiadr4.nss_resolved_pair{suffix}
WHERE {col} IN ({ids})"""
for col in ("source_id","source_id_secondary"):
    queries["optical_"+col] = f"""SELECT source_id,source_id_secondary,separation
FROM gaiadr4.optical_pair WHERE {col} IN ({ids})"""
if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(fetch,[k for k in queries if k.startswith(("pair","optical"))]))
        raise SystemExit(int(not all(results)))

