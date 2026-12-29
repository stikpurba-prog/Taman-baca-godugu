import sys,time
sys.path.insert(0,'/home/hatch/workspace/lambai-depan-rumah-paket')
from gh_api import call
for i in range(100):
    s,h,r=call('GET','/repos/stikpurba-prog/Taman-baca-godugu/actions/runs/52444376620')
    print(r['status'],r.get('conclusion'),flush=True)
    if r['status']=='completed': break
    time.sleep(60)
