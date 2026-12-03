"""Dựng video 6 cảnh: máy quay zoom nhẹ từng ảnh, chuyển cảnh mờ dần, ghép giọng đọc từng câu."""
import json, subprocess, sys
SCENE = 5.4          # giây mỗi cảnh
FADE = 0.5           # thời gian chuyển cảnh
STEP = SCENE - FADE  # cảnh k bắt đầu ở k*STEP
LEAD = 0.3           # giọng bắt đầu sau khi cảnh mở
FPS = 25
N = 6
meta = json.load(open("loi.json", encoding="utf-8"))
lines = meta["lines"]
cmd = ["ffmpeg", "-y", "-loglevel", "error"]
for i in range(N):
    cmd += ["-loop", "1", "-t", str(SCENE), "-i", f"canh{i+1}.webp"]
cmd += ["-i", "loi.mp3"]
# video: mỗi ảnh một clip có chuyển động máy quay
fc = []
for i in range(N):
    frames = int(SCENE * FPS)
    if i % 2 == 0:
        z = "min(zoom+0.0007,1.12)"
    else:
        z = "if(eq(on,1),1.12,max(zoom-0.0007,1.0))"
    fc.append(f"[{i}:v]scale=2688:1512,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps={FPS},format=yuv420p,setsar=1[c{i}]")
prev = "c0"
for i in range(1, N):
    out = f"x{i}"
    fc.append(f"[{prev}][c{i}]xfade=transition=fade:duration={FADE}:offset={round(STEP*i,3)}[{out}]")
    prev = out
# âm thanh: đặt từng câu vào đúng cảnh
alabels = []
for k, ln in enumerate(lines):
    s, e = ln["start"], ln["end"]
    delay = int((STEP * k + LEAD) * 1000)
    fc.append(f"[{N}:a]atrim=start={s}:end={e},asetpts=PTS-STARTPTS,adelay={delay}|{delay}[a{k}]")
    alabels.append(f"[a{k}]")
total = round(STEP * (N - 1) + SCENE, 3)
fc.append("".join(alabels) + f"amix=inputs={len(lines)}:normalize=0:dropout_transition=0,apad,atrim=duration={total}[aout]")
cmd += ["-filter_complex", ";".join(fc), "-map", f"[{prev}]", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
        "-t", str(total), "video_canh.mp4"]
subprocess.run(cmd, check=True)
print("xong: video_canh.mp4", total, "s")
