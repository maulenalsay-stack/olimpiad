# Мысал: «Жусан иісі» буктрейлерінде (16 клип × 6 с, 89 с) жұмыс істеген скрипт.
# Жаңа жобада жолдарды, клип ретін, атауларды және уақыттарды бейімде.
import glob, subprocess, sys
U='/root/.claude/uploads/615cb10a-fd94-5333-9472-15385ac24f2a'
order='1 2 3 4 5 6 7 8 9 96 10 11 12 13 14 15'.split()
files=[glob.glob(f'{U}/*-{n}.mp4')[0] for n in order]
D=6.041667; X=0.5; W,H=1344,896
quiet={'4':0.25,'15':0.25}
F='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
FR='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
args=['ffmpeg','-v','error','-y']
for f in files: args+=['-i',f]
fc=[]
for i,n in enumerate(order):
    fc.append(f'[{i}:v:0]scale={W}:{H}:flags=lanczos,setsar=1,fps=24,format=yuv420p,settb=AVTB[v{i}]')
    fc.append(f'[{i}:a:0]aresample=48000,volume={quiet.get(n,1.0)}[a{i}]')
v='v0'; a='a0'
for i in range(1,len(order)):
    off=i*(D-X)
    fc.append(f'[{v}][v{i}]xfade=transition=fade:duration={X}:offset={off:.3f}[vx{i}]')
    fc.append(f'[{a}][a{i}]acrossfade=d={X}[ax{i}]')
    v=f'vx{i}'; a=f'ax{i}'
T=len(order)*D-(len(order)-1)*X
def dt(text,font,size,y,t0,t1):
    al=f"if(lt(t,{t0}),0,if(lt(t,{t0}+0.8),(t-{t0})/0.8,if(lt(t,{t1}-0.8),1,if(lt(t,{t1}),({t1}-t)/0.8,0))))"
    return (f"drawtext=fontfile={font}:text='{text}':fontsize={size}:fontcolor=white:"
            f"shadowcolor=black@0.7:shadowx=3:shadowy=3:x=(w-text_w)/2:y={y}:alpha='{al}'")
titles=[dt('Сайын Мұратбеков',FR,46,'h*0.31',0.6,5.6),
        dt('ЖУСАН ИІСІ',F,96,'h*0.45',1.2,5.6),
        dt('Жусан иісі',F,80,'h*0.40',T-5.0,T-0.2),
        dt('Сайын Мұратбеков · Оқыңыз',FR,40,'h*0.53',T-4.4,T-0.2)]
fc.append(f'[{v}]'+','.join(titles)+f',fade=t=in:st=0:d=0.8,fade=t=out:st={T-1.0:.3f}:d=1.0[vout]')
fc.append(f'[{a}]afade=t=in:st=0:d=0.8,afade=t=out:st={T-1.2:.3f}:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11[aout]')
args+=['-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]',
       '-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart',
       '-c:a','aac','-b:a','192k','-ar','48000',sys.argv[1]]
subprocess.run(args,check=True); print('T=',round(T,2))
