#!/usr/bin/env python3
"""'Sözler' tarzı video: söze uygun hızlı kesilen Pixabay sahneleri, ortada iki satır yazı
(üst: beyaz C059 Bold, alt: sarı Z003 el yazısı), seslendirme + sentez müzik, sonda ortada logo.
Kullanım: python3 -I make.py spec.json
spec = {"work": "/tmp/is", "vo": "vo.mp3", "logo": "logo.png", "out": "out.mp4", "voDelay": 0.8,
  "scenes": [{"file": "clips/123.mp4", "start": 1.5, "dur": 1.0}, ...],   # toplam = video süresi; son sahne logo için >=2.8 sn
  "beats": [{"a": 1.0, "b": 2.2, "top": "Bu", "bottom": "arada!"}, {"a":4.9,"b":5.9,"top":"","bottom":"Gevşemeyin,"}],
  "logoAt": 12.9}
beats a/b = videodaki saniye (seslendirme kelime zamanı + voDelay). Son beat logoAt'ta bitsin."""
import json, os, subprocess, sys
S = json.load(open(sys.argv[1])); W = S["work"]; os.makedirs(W + "/seg", exist_ok=True); os.makedirs(W + "/txt", exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
FW = "/usr/share/fonts/opentype/urw-base35/C059-Bold.otf"; FS = "/usr/share/fonts/opentype/urw-base35/Z003-MediumItalic.otf"
def run(a): subprocess.run(a, check=True)
segs = []
for i, s in enumerate(S["scenes"]):
    o = f"{W}/seg/{i:02d}.mp4"; segs.append(o)
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(s["start"]), "-t", str(s["dur"]), "-i", s["file"], "-an", "-vf",
         "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=saturation=0.92:contrast=1.04,setsar=1",
         "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", o])
open(W + "/cat.txt", "w").write("".join(f"file '{p}'\n" for p in segs))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", W + "/cat.txt", "-c", "copy", W + "/broll.mp4"])
DUR = sum(s["dur"] for s in S["scenes"]); LA = S["logoAt"]
run(["python3", "-I", HERE + "/music.py", W + "/music.wav", str(DUR)])
f = []; n = 0
def dt(font, txt, size, color, y, a, b):
    global n
    p = f"{W}/txt/{n}.txt"; open(p, "w").write(txt); n += 1
    al = f"if(lt(t,{a}+0.18),(t-{a})/0.18,if(gt(t,{b}-0.12),({b}-t)/0.12,1))"
    return (f"drawtext=fontfile={font}:textfile={p}:fontsize={size}:fontcolor={color}:x=(w-tw)/2:y={y}"
            f":shadowcolor=black@0.75:shadowx=4:shadowy=5:enable='between(t,{a},{b})':alpha='{al}'")
for bt in S["beats"]:
    a, b = bt["a"], bt["b"]
    if bt.get("top"):
        f.append(dt(FW, bt["top"], 70, "white", 790, a, b)); f.append(dt(FS, bt["bottom"], 108, "0xFFD23F", 870, a, b))
    else:
        f.append(dt(FS, bt["bottom"], 124, "0xFFD23F", 830, a, b))
d = int(S.get("voDelay", 0.8) * 1000)
fc = (f"[0:v]drawbox=x=0:y=0:w=iw:h=ih:color=black@0.22:t=fill,drawbox=x=0:y=0:w=iw:h=ih:color=black@0.35:t=fill:enable='gte(t,{LA})',"
      + ",".join(f) + "[v1];"
      f"[1:v]scale=600:-1,format=rgba,fade=in:st={LA+0.1}:d=0.6:alpha=1[lg];[v1][lg]overlay=(W-w)/2:(H-h)/2:enable='gte(t,{LA})'[v];"
      f"[2:a]adelay={d}|{d},asplit[vo][vk];[3:a]volume=0.35[m];[m][vk]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[md];"
      f"[md][vo]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5,atrim=0:{DUR},afade=out:st={DUR-1}:d=1[a]")
run(["ffmpeg", "-v", "error", "-y", "-i", W + "/broll.mp4", "-loop", "1", "-t", str(DUR), "-i", S["logo"], "-i", S["vo"], "-i", W + "/music.wav",
     "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(DUR), "-r", "30", "-c:v", "libx264", "-crf", "19", "-preset", "medium",
     "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", S["out"]])
print("ok", S["out"], DUR)
