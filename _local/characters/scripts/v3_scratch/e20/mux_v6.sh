#!/bin/sh
# Mux of clip v6 (E20 step B). Copy of e19/mux_v5.sh: paths v6 only (absolute), same settings, same v4 grade.
C="C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips"
ffmpeg -n -loglevel error -framerate 24 -i "$C/clip_v6/frames/f_%04d.png" -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart "$C/Maria_clip_v6.mp4"
ffmpeg -n -loglevel error -framerate 24 -i "$C/clip_v6/frames/f_%04d.png" -vf "eq=contrast=1.05:saturation=0.96,vignette=PI/5,noise=alls=3:allf=t" -c:v libx264 -pix_fmt yuv420p -crf 20 -preset slow -movflags +faststart "$C/Maria_clip_v6_grade.mp4"
ls -l "$C/Maria_clip_v6.mp4" "$C/Maria_clip_v6_grade.mp4"
for f in "$C/Maria_clip_v6.mp4" "$C/Maria_clip_v6_grade.mp4"; do
  ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames -show_entries format=duration -of compact "$f"
done
