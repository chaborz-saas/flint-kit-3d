"""Contrôle du son : niveaux, écrêtage, silences, note dominante à chaque coupe. python3 controle_son.py"""
import wave, numpy as np, trajet as T
w = wave.open('../rendus/film/noel.wav'); fe = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(float) / 32768
print('durée %.2f crête %.2f échantillons à fond %d' % (len(a) / fe, abs(a).max(), (abs(a) > .995).sum()))
r = [np.sqrt((a[int(k * fe / 4):int((k + 1) * fe / 4)] ** 2).mean()) for k in range(int(len(a) / fe * 4))]
print('quarts de seconde presque muets (<.012) :', [round(k / 4, 2) for k, v in enumerate(r) if v < .012])
for n, x, y in (('début', 0, T.TJ), ('guirlandes', T.TJ, T.T1), ('boîte', T.T1, T.T2), ('ouverture', T.T2, T.TF), ('coeur', T.TF, T.TOTAL)): s = a[int(x * fe):int(y * fe)]; print('%-11s %.2f à %.2f niveau %.3f crête %.2f' % (n, x, y, np.sqrt((s ** 2).mean()), abs(s).max()))
def dom(t, bas=600, haut=1900): s = a[int((t + .02) * fe):int((t + .11) * fe)]; F = abs(np.fft.rfft(s * np.hanning(len(s)), 65536)); v = np.fft.rfftfreq(65536, 1 / fe); m = (v > bas) & (v < haut); return round(float(v[m][F[m].argmax()]))
N = T.NOIRE; print('montée du sapin', [dom(T.TJ - 6 * N + k * N / 2) for k in range(-4, 4)]); print('phrase 1', [dom(T.TJ + b * N) for b in (0, 1, 2, 4, 5, 6, 8, 9, 10, 12)]); print('phrase 2', [dom(T.T1 + b * N) for b in range(13)]); print('reprise ', [dom(T.T2 + b * N) for b in (0, 1, 2, 4, 5, 6, 8, 9, 10, 12)]); print('coeur   ', [dom(t) for t in T.COEUR[:5]])
