#!/bin/sh
# Star chat mux of clip v5 (E19) (copy of h10/mux_v3.sh) (run from the project root).
cd "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove"
ffmpeg -y -loglevel error -framerate 24 -i _local/characters/clips/clip_v5/frames/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 -movflags +faststart _local/characters/clips/Maria_clip_v5.mp4
ffmpeg -y -loglevel error -framerate 24 -i _local/characters/clips/clip_v5/frames/f_%04d.png -vf "eq=contrast=1.05:saturation=0.96,vignette=PI/5,noise=alls=3:allf=t" -c:v libx264 -pix_fmt yuv420p -crf 20 -preset slow -movflags +faststart _local/characters/clips/Maria_clip_v5_grade.mp4
ls -l _local/characters/clips/Maria_clip_v5.mp4 _local/characters/clips/Maria_clip_v5_grade.mp4
for f in _local/characters/clips/Maria_clip_v5.mp4 _local/characters/clips/Maria_clip_v5_grade.mp4; do
  ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate,nb_read_frames -show_entries format=duration -of compact "$f"
done
