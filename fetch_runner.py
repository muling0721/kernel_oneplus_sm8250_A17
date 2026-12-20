import json, os, sys, time, urllib.request, concurrent.futures, subprocess, shutil
os.makedirs('out', exist_ok=True)
payload=json.load(open('fetch_payload.json'))

def fetch_range(url, a, b, tries=8, timeout=120):
    for k in range(tries):
        try:
            req=urllib.request.Request(url, headers={'Range':f'bytes={a}-{b}','User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d=r.read()
            if len(d)==b-a+1: return d
        except Exception as e:
            print('retry', a, b, repr(e)[:100], flush=True)
            time.sleep(min(10, 1+k*2))
    return None

def run_block(name, chunks, urls, path, workers=24):
    d=name+'_chunks'
    os.makedirs(d, exist_ok=True)
    def get_chunk(c):
        p=d+'/'+c['file']
        if os.path.exists(p) and os.path.getsize(p)==c['size']: return True
        n=len(urls)
        for k in range(10):
            u=urls[(k + sum(map(ord,c['file']))) % n] + path
            data=fetch_range(u, c['start'], c['end'], tries=1, timeout=120)
            if data:
                open(p,'wb').write(data); return True
            time.sleep(min(15, 1+k*2))
        return False
    t0=time.time(); ok=0; fail=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        for r in ex.map(get_chunk, chunks):
            if r: ok+=1
            else: fail+=1
            if (ok+fail)%50==0: print(name, ok, fail, round(time.time()-t0), flush=True)
    print(name,'done ok',ok,'fail',fail,'secs',round(time.time()-t0), flush=True)
    if fail: sys.exit(1)
    print(subprocess.run("tar -cf - -C %s . | split -b 1300M - out/rem_%s.tar.part." % (d,name), shell=True).returncode, flush=True)
    shutil.rmtree(d)

if 'xiaomi' in payload:
    x=payload['xiaomi']; run_block('xiaomi', x['chunks'], x['urls'], x['path'])

if 'los' in payload and payload['los'].get('missing'):
    l=payload['los']; SEG=l['seg']; total=l['total']
    os.makedirs('los_segs', exist_ok=True)
    def get_seg(i):
        a=i*SEG; b=min(total,(i+1)*SEG)-1
        for k in range(10):
            u=l['urls'][(i+k)%len(l['urls'])] + l['path']
            data=fetch_range(u, a, b, tries=1, timeout=120)
            if data:
                open('los_segs/%d'%i,'wb').write(data); return True
        return False
    t0=time.time(); ok=0; fail=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        for r in ex.map(get_seg, l['missing']):
            if r: ok+=1
            else: fail+=1
            if (ok+fail)%50==0: print('los', ok, fail, round(time.time()-t0), flush=True)
    print('los done ok',ok,'fail',fail,'secs',round(time.time()-t0), flush=True)
    if fail: sys.exit(1)
    print(subprocess.run("tar -cf - -C los_segs . | split -b 1300M - out/rem_los.tar.part.", shell=True).returncode, flush=True)
    shutil.rmtree('los_segs')

print(subprocess.run("ls -la out && df -h . && du -sh out", shell=True).returncode, flush=True)
