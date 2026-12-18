"""Read-only ESA TAP counts. Run with py gaia_first_counts.py."""
import csv
import io
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

OUT = Path("counts")
V = "gaiadr4.nss_orbital_alternative_validation_criteria_k1_a0"
GOLD = "v.gold_sample = 'true'"
queries = {
    "strict_parent": f"""SELECT source_id,m2_dark,strict_sample,metallicity_conditionned,model_type
FROM {V} WHERE m2_dark >= 120 AND m2_dark <= 240 AND p_dark >= 0.9 AND c_bright < 0.1
AND spectral_range='G9-M1.5' AND strict_sample='true' AND metallicity_conditionned='true'""",
    "schema": """SELECT table_name,column_name,unit,description FROM TAP_SCHEMA.columns
WHERE table_name IN ('gaiadr4.nss_resolved_pair','gaiadr4.nss_resolved_pair_supp',
'gaiadr4.optical_pair','gaiadr4.nss_multiplicity','gaiadr4.nss_two_body_orbit')""",
    "multiplicity": f"""SELECT m.source_id,m.number_of_pairs,m.related_sources
FROM gaiadr4.nss_multiplicity AS m JOIN {V} AS v ON v.source_id=m.source_id
WHERE {GOLD}""",
}
for suffix in ("", "_supp"):
    orbit = "nss_two_body_orbit" + suffix
    flagged = "5687003687404146816" if suffix else "1998672961158273024,620486507845209088,2812340741425955456"
    queries["flagged"+suffix] = f"""SELECT source_id,bit_index,correlations FROM gaiadr4.{orbit}
WHERE source_id IN ({flagged}) AND solution_type='OrbitalAlternative'"""
    join = f"""FROM {V} AS v JOIN gaiadr4.{orbit} AS o
ON o.source_id=v.source_id AND o.solution_type=v.solution_type"""
    queries["gold"+suffix] = f"""SELECT v.source_id,v.solution_type,v.solution_origin,
v.m2_dark,v.p_dark,v.c_bright,v.dbic_k1_hp,o.period,o.eccentricity,o.inclination,
o.pos_ascending_node,o.ra,o.dec,o.parallax,o.pmra,o.pmdec
{join} WHERE {GOLD}"""
    queries["control"+suffix] = f"""SELECT v.source_id,v.solution_type,v.solution_origin,
v.m2_dark,v.p_dark,v.c_bright,v.spectral_range,v.tier,v.strict_sample,o.period,o.parallax
{join} WHERE v.m2_dark >= 120 AND v.m2_dark <= 240
AND v.p_dark >= 0.9 AND v.c_bright < 0.1 AND v.solution_origin='{orbit}'"""

def fetch(name):
    query = queries[name]
    url = "https://gea.esac.esa.int/tap-server/tap/sync?" + urllib.parse.urlencode(
        dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC=100000, QUERY=query))
    try:
        with urllib.request.urlopen(url, timeout=360) as response:
            raw = response.read().decode("utf-8-sig")
        rows = list(csv.reader(io.StringIO(raw)))
        if not rows or rows[0][0] not in ("source_id","table_name") or len(rows)>=100001 or any(len(r)!=len(rows[0]) for r in rows):
            raise ValueError(raw[:350])
        (OUT / (name+".csv")).write_text(raw, encoding="utf8",newline="")
        print(name,len(rows)-1,flush=True)
        return True
    except Exception as e:
        print(name, e, getattr(e,"read",lambda:b"")()[:500],flush=True)
        return False

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        sys.exit(int(not all(list(pool.map(fetch,sys.argv[1:] or queries)))))


