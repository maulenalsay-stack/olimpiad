#!/usr/bin/env python3
"""Әмбебап монтаж құралы: клиптерді біріктіру + түс + атаулар + музыка + диктор + субтитр.

Қолдану:  python3 assemble.py config.json

config.json мысалы:
{
  "clips": ["01.mp4", "02.mp4", "03.mp4"],      // ретімен
  "out": "Экспорты/черновик_v1.mp4",
  "size": [1920, 1080],                           // 16:9; 9:16 үшін [1080, 1920]
  "fps": 24,
  "xfade": 0.5,                                   // клип арасындағы ауысу, 0 = тікелей кесу
  "trim": {"02.mp4": [0.5, 6.0]},                 // қажет болса клиптің бір бөлігі [басы, соңы]
  "grade": "film",                                // "film" | "clean" | "none" | ffmpeg фильтр жолы
  "clip_audio": 0.25,                             // клиптердің өз дыбысы (0 = өшіру)
  "clip_audio_override": {"03.mp4": 0.8},         // жеке клипке басқа деңгей
  "music": "music.mp3", "music_vol": 0.9,
  "voice": "voice.wav", "voice_start": 5.0, "voice_vol": 1.5,   // диктор (пайдаланушының дауысы)
  "subtitles": "subs.ass",                        // .ass немесе .srt
  "titles": [
    {"text": "ЖУСАН ИІСІ", "start": 1.0, "end": 5.5, "size": 0.105, "y": 0.45, "bold": true},
    {"text": "Сайын Мұратбеков", "start": 0.6, "end": 5.5, "size": 0.05, "y": 0.31}
  ],
  "font": "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
  "font_bold": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
  "fade": 0.8,
  "crf": 22
}
Атаулардағы size және y — кадр биіктігінің үлесі (0..1).
Әртүрлі өлшемдегі клиптер (Veo 16:9, Grok 3:2, т.б.) кадрды толтырып қиылады (crop).
"""
import json, subprocess, sys, os

GRADES = {
    "film": ("eq=saturation=0.8:contrast=0.97:gamma=1.02,"
             "curves=master=0/0.045 0.5/0.5 1/0.94,"
             "colorbalance=rs=0.04:gs=0.01:bs=-0.05:rh=0.03:bh=-0.04,"
             "noise=alls=8:allf=t,vignette=angle=PI/6"),
    "clean": "eq=saturation=1.05:contrast=1.03,unsharp=5:5:0.4",
    "none": "",
}

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
                          "-of", "json", path], capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    has_audio = any(s.get("codec_type") == "audio" for s in j.get("streams", []))
    return float(j["format"]["duration"]), has_audio

def esc(t):
    return t.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’").replace("%", "\\%")

def main(cfg_path):
    c = json.load(open(cfg_path, encoding="utf8"))
    base = os.path.dirname(os.path.abspath(cfg_path))
    P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
    W, H = c.get("size", [1920, 1080]); fps = c.get("fps", 24); X = c.get("xfade", 0.5)
    grade = GRADES.get(c.get("grade", "film"), c.get("grade", ""))
    clips = c["clips"]; trims = c.get("trim", {})
    args = ["ffmpeg", "-v", "error", "-y"]; fc = []; durs = []
    for i, name in enumerate(clips):
        d, has_a = probe(P(name))
        t0, t1 = trims.get(name, [0, d])
        args += ["-ss", str(t0), "-t", str(t1 - t0), "-i", P(name)]
        durs.append(t1 - t0)
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
              f"setsar=1,fps={fps}" + (f",{grade}" if grade else "") + ",format=yuv420p,settb=AVTB")
        fc.append(f"[{i}:v:0]{vf}[v{i}]")
        vol = c.get("clip_audio_override", {}).get(name, c.get("clip_audio", 0.25))
        if has_a:
            fc.append(f"[{i}:a:0]aresample=48000,aformat=channel_layouts=stereo,volume={vol}[a{i}]")
        else:
            fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{durs[-1]}[a{i}]")
    v, a, t = "v0", "a0", durs[0]
    for i in range(1, len(clips)):
        if X > 0:
            fc.append(f"[{v}][v{i}]xfade=transition=fade:duration={X}:offset={t - X:.3f}[vx{i}]")
            fc.append(f"[{a}][a{i}]acrossfade=d={X}[ax{i}]")
            t += durs[i] - X
        else:
            fc.append(f"[{v}][v{i}]concat=n=2:v=1:a=0[vx{i}]")
            fc.append(f"[{a}][a{i}]concat=n=2:v=0:a=1[ax{i}]")
            t += durs[i]
        v, a = f"vx{i}", f"ax{i}"
    T = t; fade = c.get("fade", 0.8)
    vchain = []
    if c.get("subtitles"):
        vchain.append(f"subtitles='{P(c['subtitles'])}'")
    for tt in c.get("titles", []):
        font = (c.get("font_bold", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf") if tt.get("bold")
                else c.get("font", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))
        s, e = tt["start"], tt["end"]
        al = f"if(lt(t,{s}),0,if(lt(t,{s}+0.8),(t-{s})/0.8,if(lt(t,{e}-0.8),1,if(lt(t,{e}),({e}-t)/0.8,0))))"
        vchain.append(f"drawtext=fontfile={font}:text='{esc(tt['text'])}':fontsize=h*{tt.get('size', 0.06)}:"
                      f"fontcolor={tt.get('color', 'white')}:shadowcolor=black@0.7:shadowx=3:shadowy=3:"
                      f"x=(w-text_w)/2:y=h*{tt.get('y', 0.45)}:alpha='{al}'")
    vchain.append(f"fade=t=in:st=0:d={fade},fade=t=out:st={T - fade:.3f}:d={fade}")
    fc.append(f"[{v}]" + ",".join(vchain) + "[vout]")
    mix = [f"[{a}]"]; n_in = len(clips)
    if c.get("voice"):
        args += ["-i", P(c["voice"])]; vi = n_in; n_in += 1
        ms = int(c.get("voice_start", 0) * 1000)
        fc.append(f"[{vi}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,"
                  f"volume={c.get('voice_vol', 1.5)},adelay={ms}|{ms},apad[voice]")
        fc.append("[voice]asplit=2[vo][sc]")
    if c.get("music"):
        args += ["-i", P(c["music"])]; mi = n_in; n_in += 1
        fc.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,volume={c.get('music_vol', 0.9)},"
                  f"atrim=0:{T:.3f},afade=t=out:st={max(0, T - 2):.3f}:d=2[mus0]")
        if c.get("voice"):
            fc.append("[mus0][sc]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=600[mus]")
        else:
            fc.append("[mus0]anull[mus]")
        mix.append("[mus]")
    if c.get("voice"):
        mix.append("[vo]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,"
              f"afade=t=in:st=0:d={fade},afade=t=out:st={T - fade:.3f}:d={fade},"
              f"loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
    out = P(c["out"]); os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    args += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-t", f"{T:.3f}",
             "-c:v", "libx264", "-preset", "medium", "-crf", str(c.get("crf", 22)), "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    subprocess.run(args, check=True)
    print(f"OK {out}  ұзақтығы={T:.2f} с  клип={len(clips)}")

if __name__ == "__main__":
    main(sys.argv[1])
