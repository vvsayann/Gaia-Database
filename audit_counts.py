"""Validate catalogue joins and produce direction-free close-pair screening counts."""
import csv
import io
import math
import re
import zipfile
from collections import Counter
from pathlib import Path

out = Path("counts")

def read(name):
    with (out / (name + ".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))

def index(rows):
    result = {r["source_id"]: r for r in rows}
    if len(result) != len(rows) or any(not k.isdigit() for k in result):
        raise ValueError("Non-unique or invalid source identifier")
    return result

def compare(a, b, fields):
    assert a.keys() == b.keys()
    for key, row in a.items():
        for field in fields:
            local = field + "_orbit" if field in ("ra","dec","pmra","pmdec","parallax") else field
            x, y = row[local], b[key][field]
            assert x == y or math.isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-12), (key,field,x,y)

def edge(a,b):
    return tuple(sorted((a,b)))

def components(edges):
    groups = {}
    for a,b in edges:
        group = groups.get(a,{a}) | groups.get(b,{b})
        for key in group:
            groups[key] = group
    return len({min(group) for group in groups.values()})

def audit():
    with open("gold_master.csv",newline="",encoding="utf8") as f:
        gold = index(list(csv.DictReader(f)))
    with zipfile.ZipFile(next(Path().glob("alignment_checks*.zip"))) as z:
        inputs = index(list(csv.DictReader(io.TextIOWrapper(z.open("alignment_checks/gold_alignment_inputs.csv")))))
    compare(gold,inputs,inputs[next(iter(inputs))].keys() & gold[next(iter(gold))].keys())
    archive = index(read("gold")+read("gold_supp"))
    compare(gold,archive,next(iter(archive.values())).keys())
    flagged=index(read("flagged")+read("flagged_supp"))
    for r in gold.values():
        assert r["gold_sample"].lower()=="true" and float(r["m2_dark"])<120
        assert 300<=float(r["period"])<=3000 and float(r["parallax_orbit"])>=5
        assert float(r["p_dark"])>=.9 and float(r["c_bright"])<.1
        corr = list(map(float,r["correlations"].strip("()").split(",")))
        assert len(corr)==136
        bad = [x for x in corr if not abs(x)<=1]
        if bad:
            assert flagged[r["source_id"]]["correlations"] == r["correlations"]
            print("Flagged correlations",r["source_id"],r["solution_origin"],len(bad),bad[:3])
    print("Gold, below 13 MJ, bit masks",len(gold),sum(float(r["m2_dark"])<13 for r in gold.values()),Counter(r["bit_index"] for r in gold.values()))
    mult = index(read("multiplicity"))
    assert mult.keys() <= gold.keys()
    links=set()
    for host,r in mult.items():
        neighbours = re.findall(r"\d+",r["related_sources"])
        assert len(set(neighbours)) == int(r["number_of_pairs"])
        links.update(edge(host,n) for n in neighbours)
    print("Multiplicity hosts, links",len(mult),len(links),Counter(r["number_of_pairs"] for r in mult.values()))
    pairs, optical = {}, set()
    for col in ("source_id","source_id_secondary"):
        for r in read("optical_"+col):
            optical.add(edge(r["source_id"],r["source_id_secondary"]))
        for suffix in ("","_supp"):
            for r in read("pair"+suffix+"_"+col):
                key = edge(r["source_id"],r["source_id_secondary"])
                pairs.setdefault(key,[])
                if r not in pairs[key]:
                    pairs[key].append(r)
    print("Resolved, optical, overlap, unclassified, extra",len(pairs),len(optical),len(optical & pairs.keys()),len(links-pairs.keys()-optical),len((pairs.keys()|optical)-links))
    rows=[]
    for a,b in sorted(links):
        for host,other in ((a,b),(b,a)):
            if host not in gold:
                continue
            models = pairs.get((a,b),[])
            r = models[0] if models else {}
            status = "optical" if (a,b) in optical else "resolved" if r else "unclassified"
            mas = float(r["separation"]) if r else None
            au = mas/float(gold[host]["parallax_orbit"]) if mas else None
            passed = status=="resolved" and mas>2000 and au<700
            if models:
                assert all((float(m["separation"])>2000 and float(m["separation"])/float(gold[host]["parallax_orbit"])<700)==(mas>2000 and au<700) for m in models)
            rows.append(dict(host=host,other=other,status=status,model="|".join(m["solution_type"] for m in models),
                             mas=mas,projected_au=au,geometry_pass=passed))
    with (out/"screen.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for label,subset in [("Resolved",[r for r in rows if r["status"]=="resolved"]),
                         ("Geometry",[r for r in rows if r["geometry_pass"]])]:
        print(label,len(subset),len({r["host"] for r in subset}),components([(r["host"],r["other"]) for r in subset]),Counter(r["model"] for r in subset))
    control=read("control")+read("control_supp")
    matched=[r for r in control if 300<=float(r["period"])<=3000 and float(r["parallax"])>=5 and r["spectral_range"]=="G9-M1.5"]
    print("Control rows, matched hosts, strict matched hosts",len(control),len({r["source_id"] for r in matched}),len({r["source_id"] for r in matched if r["strict_sample"]=="true"}))

if __name__=="__main__":
    audit()


