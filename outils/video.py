"""Des images à la vidéo : python3 outils/video.py <dossier d'images> <sortie.mp4> [images par seconde] [son.wav]. Avec ffmpeg s'il est là, sinon les outils du Mac."""
import sys, os, shutil, subprocess as S, tempfile
d, o = sys.argv[1], os.path.abspath(sys.argv[2]); ips = sys.argv[3] if len(sys.argv) > 3 else '24'; son = sys.argv[4] if len(sys.argv) > 4 else None; ICI = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(ICI, '..', 'noel', 'scripts')
prem = sorted(f for f in os.listdir(d) if f.endswith(('.png', '.jpg')))[0]; ext = prem[-3:]
if shutil.which('ffmpeg'):
    S.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', ips, '-start_number', str(int(prem[:-4])), '-i', os.path.join(d, '%0' + str(len(prem) - 4) + 'd.' + ext)] + (['-i', son, '-c:a', 'aac', '-b:a', '192k', '-t', str(sum(f.endswith(ext) for f in os.listdir(d)) / float(ips))] if son else []) + ['-c:v', 'libx264', '-crf', '17', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', o], check=True)
elif sys.platform == 'darwin':
    with tempfile.TemporaryDirectory() as t:
        m = os.path.join(t, 'muet.mp4') if son else o; S.run(['swift', os.path.join(W, 'encode.swift'), d, ips, m], check=True, stderr=S.DEVNULL)
        if son: a = os.path.join(t, 'son.m4a'); S.run(['afconvert', '-f', 'm4af', '-d', 'aac', '-b', '192000', son, a], check=True); S.run(['swift', os.path.join(W, 'son.swift'), m, a, o], check=True, stderr=S.DEVNULL)
else: sys.exit('Il faut ffmpeg pour fabriquer la vidéo.')
print('VIDEO', o, os.path.getsize(o) // 1000, 'ko')
