#!/bin/bash
# Фондық күй («Ерке сылқым»): баяу, диктор мен айтыс кезінде одан да бәсеңдейді. Қолданылуы: mix_music.sh IN.mp4 OUT.mp4
IN=$1; OUT=$2; T=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
ffmpeg -v error -y -i "$IN" -ss 1.3 -i assets/music_erke_sylkym.mp3 -filter_complex \
"[0:a]aresample=48000,asplit=2[vo][sc];[1:a]aresample=48000,atrim=0:$T,asetpts=PTS-STARTPTS,volume=0.10,afade=t=in:d=1.2,afade=t=out:st=$(python3 -c "print($T-3)"):d=3[m];[m][sc]sidechaincompress=threshold=0.015:ratio=10:attack=40:release=700[md];[vo][md]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[o]" \
-map 0:v -map "[o]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$OUT"
