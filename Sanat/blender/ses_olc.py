import numpy as np, wave, sys, os, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ses
from ses import *
def f0(y, lo=80, hi=1500):
    y = y[len(y)//3:len(y)//3+8192] ; y = y - y.mean(); a = np.fft.irfft(np.abs(np.fft.rfft(y, 32768))**2); i0, i1 = int(SR/hi), int(SR/lo); k = i0+np.argmax(a[i0:i1]); p = .5*(a[k-1]-a[k+1])/(a[k-1]-2*a[k]+a[k+1]); return SR/(k+p), a[k]/a[0]
print("klarnet perde (hedef -> olculen, cent, periyodiklik)")
for f in (165, 220, 233, 311, 392, 440, 587, 660):
    n = int(.6*SR); y = clarinet(np.full(n, float(f)), np.full(n, .86)); g, r = f0(y); sp = np.abs(np.fft.rfft(y[8000:8000+16384]*np.hanning(16384))); h = [sp[int(round(f*k*16384/SR))-3:int(round(f*k*16384/SR))+4].max() for k in range(1,7)]; print(f, round(g,1), round(1200*np.log2(g/f)), round(r,2), "harm dB", [round(20*np.log10(x/h[0])) for x in h], "tepe", round(np.abs(y).max(),2))
print("cura"); 
for f in (220, 294, 440): g, r = f0(cura(f, 1.0)); print(f, round(g,1), round(1200*np.log2(g/f)), round(r,2))
print("dosya: sure tepe rms-dB kirpma% merkez-Hz")
def rd(p): w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels())/32768; return x
for p in sorted(os.listdir(OUT)):
    if p.endswith(".wav") and not ("hece" in p and p[-5] not in "036"):
        x = rd(f"{OUT}/{p}"); m = x.mean(1); X = np.abs(np.fft.rfft(m)); fr = np.fft.rfftfreq(len(m), 1/SR); print(f"{p:24s} {len(x)/SR:5.2f} {np.abs(x).max():.2f} {20*np.log10(np.sqrt((x**2).mean())+1e-9):6.1f} {(np.abs(x)>.985).mean()*100:.2f} {int((X*fr).sum()/X.sum())}")
def png(a, path):
    a = (np.clip(a, 0, 1)*255).astype(np.uint8); h, w = a.shape; raw = b''.join(b'\0'+a[i].tobytes() for i in range(h)); c = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d)); open(path, 'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 0, 0, 0, 0))+c(b'IDAT', zlib.compress(raw))+c(b'IEND', b''))
def spec(x, W=560, Hh=200):
    N = 2048; st = max(1, (len(x)-N)//W); S = np.stack([np.abs(np.fft.rfft(x[i*st:i*st+N]*np.hanning(N))) for i in range(min(W, (len(x)-N)//st))], 1); fr = np.geomspace(60, 11000, Hh); k = (fr*N/SR).astype(int); S = 20*np.log10(S[k]+1e-4); S = S[::-1]; S = np.clip((S-S.max()+70)/70, 0, 1); return np.pad(S, ((0, 6), (0, W-S.shape[1]+6)))
rows = [np.hstack([spec(rd(f"{OUT}/{n}.wav").mean(1)[:SR*lim]) for n, lim in r]) for r in ((("muzik_menu", 12), ("nurten_kizgin", 9)), (("nurten_gulus", 9), ("zil", 9)), (("gicirti", 9), ("kapi_carp", 9)))]
png(np.vstack(rows), os.path.join(OUT, "..", "..", "..", "Sanat", "onizleme", "ses.png"))
