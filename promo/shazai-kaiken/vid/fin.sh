PY=python3
$PY varC.py all 0 shazai.mp4 2>&1 | tail -3
ffmpeg -v error -y -i shazai.mp4 -c:v libx264 -crf 24 -preset medium -pix_fmt yuv420p -c:a copy -movflags +faststart shazai_light.mp4
ffmpeg -v error -y -i shazai.mp4 -vf "fps=1,scale=240:-1,tile=9x6" -frames:v 1 e.png
ffprobe -v error -show_entries stream=codec_name,nb_frames,duration -of csv=p=0 shazai.mp4; ls -lh shazai*.mp4
ffmpeg -hide_banner -i shazai.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):'
ffmpeg -v error -y -i shazai.mp4 -vf scale=16:16,format=gray -f rawvideo b.raw; python3 -c "
b=open('b.raw','rb').read();a=[sum(b[i:i+256])/256 for i in range(0,len(b),256)];print('bright jumps',[(i+1,round(a[i+1]-a[i])) for i in range(len(a)-1) if a[i+1]-a[i]>9])"
