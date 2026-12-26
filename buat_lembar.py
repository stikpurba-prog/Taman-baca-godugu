# buat_lembar.py — otomatis frame lambai semua karakter aktif dari code kita.
import sys, types, json
sys.modules['playwright'] = types.ModuleType('playwright')
sys.modules['playwright.sync_api'] = types.SimpleNamespace(sync_playwright=None)
import animasi as A
AKTIF = ['01_kecil','03_kecil','05_sd','07_sd','09_sd','10_muda','12_muda','14_muda','15_muda','16_tua','18_tua','19_kecil','20_kecil','21_sd','22_sd','23_muda','24_muda','25_muda','26_tua','27_ibu','28_ibu','29_ibu','30_muda','31_muda','32_muda','33_bapak','34_bapak','35_bapak']
out = {}
for c in AKTIF:
    a = {'durasi':1,'fps':24,'latar':False,'pemain':[{'karakter':c,'sudut':'depan','x':800,
         'aksi':[{'nama':'lambai','mulai':0,'selesai':1},{'nama':'senyum','mulai':0,'selesai':1}]}]}
    out[c] = {'html': A.halaman(a),
              'poses': [dict(A.pose(a['pemain'][0],0,n/24,1), balik=1) for n in range(24)]}
json.dump({'js': A.JS, 'karakter': out}, open('maps-godugu/sprite-lambai.json','w'))
print('lembar lambai', len(out), 'karakter')
