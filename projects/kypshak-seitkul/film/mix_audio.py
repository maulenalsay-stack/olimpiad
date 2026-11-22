#!/usr/bin/env python3
"""Дайын видеоның дыбысын қайта араластырады (видео қайта рендерленбейді).
Диктор — негізгі; клиптердің өз дыбысы (жел, тұяқ) — өте баяу әрі диктор сөйлегенде одан да бәсеңдейді;
музыка (бар болса) — баяу әрі диктор кезінде бәсеңдейді. Соңында -16 LUFS деңгейіне келтіреді.
Қолданылуы: python3 mix_audio.py IN.mp4 OUT.mp4 [music.mp3]"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
src, out = sys.argv[1], sys.argv[2]
music = sys.argv[3] if len(sys.argv) > 3 else None
tm = json.load(open('timing.json')); T = tm['T']; LEAD, SKIP = 0.5, 0.3
AMB_VOL, MUSIC_VOL = 0.10, 0.22

ins, f = ['-i', src], []
k = 1
vo_lbl, amb_lbl = [], []
for s in tm['shots']:
    n = s['n']
    ins += ['-i', f'assets/vo/v{n:02d}.mp3']
    d = int((s['start'] + LEAD) * 1000)
    f.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={d}|{d}[v{n}]'); vo_lbl.append(f'[v{n}]'); k += 1
    a = f'assets/amb/a{n:02d}.mp3'
    if os.path.exists(a):
        ins += ['-i', a]
        d2 = int(s['start'] * 1000)
        f.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={SKIP}:{SKIP + s["len"]},asetpts=PTS-STARTPTS,'
                 f'highpass=f=80,lowpass=f=9000,afade=t=in:d=0.4,afade=t=out:st={s["len"] - 0.5}:d=0.5,volume={AMB_VOL},adelay={d2}|{d2}[a{n}]')
        amb_lbl.append(f'[a{n}]'); k += 1
f.append(f'{"".join(vo_lbl)}amix=inputs={len(vo_lbl)}:normalize=0,apad=whole_dur={T}[vo]')
f.append('[vo]asplit=3[vo_out][sc1][sc2]')
f.append(f'{"".join(amb_lbl)}amix=inputs={len(amb_lbl)}:normalize=0,apad=whole_dur={T}[amb]')
f.append('[amb][sc1]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=400[amb_d]')
beds = '[amb_d]'
if music:
    ins += ['-i', music]
    f.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{T},asetpts=PTS-STARTPTS,'
             f'afade=t=in:d=1.5,afade=t=out:st={T - 3}:d=3,volume={MUSIC_VOL}[mus]')
    f.append('[mus][sc2]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=600[mus_d]')
    beds += '[mus_d]'; n_in = 3
else:
    f.append('[sc2]anullsink'); n_in = 2
f.append(f'[vo_out]{beds}amix=inputs={n_in}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,atrim=0:{T}[mix]')
cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[mix]',
       '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True)
print('ok', out)
