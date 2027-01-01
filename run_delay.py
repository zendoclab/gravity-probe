from run_dual import case,Path,ThreadPoolExecutor,time
if __name__=='__main__':
    tasks=[(1200,.27,.001,a) for a in (1.65,1.7,1.75,1.8,1.9,2,2.1,2.2)]
    tasks += [(n,p,e,1.6) for n in (1200,2400) for p,e in [(0,.001),(.27,.0005)]]
    tasks += [(2400,.27,.001,a) for a in (1.6,1.7,1.8,2.0)]
    t0=time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        with open('delay.csv','w') as f:
            print(Path('dual.csv').read_text().splitlines()[0],file=f)
            for row in pool.map(case,tasks):print(row,file=f,flush=True)
    print(len(tasks),'late probe runs; seconds', time.perf_counter()-t0)
