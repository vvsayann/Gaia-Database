import csv,io,urllib.request,urllib.parse
from gaia_first_counts import OUT
from concurrent.futures import ThreadPoolExecutor
def download(i,hosts):

    path=OUT/f'cones_{i}.csv'

    circles=["1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{},{},{}))".format(r['ra_orbit'],r['dec_orbit'],float(r['parallax_orbit'])/1200) for r in hosts]
    q="""SELECT source_id,ra,dec,parallax,parallax_error,pmra,pmdec,pmra_error,pmdec_error,ruwe,phot_g_mean_mag
FROM gaiadr4.gaia_source WHERE parallax IS NOT NULL AND ("""+" OR ".join(circles)+")"
    data=urllib.parse.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=100000,QUERY=q)).encode()
    try:
        with urllib.request.urlopen('https://gea.esac.esa.int/tap-server/tap/sync',data,timeout=180) as resp:
            raw=resp.read().decode('utf-8-sig')
    except urllib.error.HTTPError as e:
        if e.code==408 and len(hosts)>25:
            mid=len(hosts)//2
            first=download(str(i)+"a",hosts[:mid])
            second=download(str(i)+"b",hosts[mid:])
            merged={r[0]:r for r in first[1:]+second[1:]}
            rows=[first[0],*merged.values()]
            with path.open("w",newline="") as f:
                csv.writer(f).writerows(rows)
            return rows
        print(i,e.read()[:300],flush=True)
        raise
    rows=list(csv.reader(io.StringIO(raw)))
    if rows[0][0]!='source_id' or len(rows)>=100001 or any(len(r)!=11 for r in rows):
        raise ValueError(raw[:250])
    path.write_text(raw,encoding='utf8',newline='')
    print(i,len(rows)-1,flush=True)
    return rows

def run(item):
    i,hosts=item
    if not (OUT/f"cones_{i}.csv").exists():
        download(i,hosts)

if __name__=='__main__':
    with open('gold_master.csv') as f:
        hosts=list(csv.DictReader(f))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(run,[(0,hosts[:100])]+[(i,hosts[i:i+250]) for i in range(100,len(hosts),250)]))


