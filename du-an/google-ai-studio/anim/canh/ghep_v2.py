"""Ghép lại: mỗi câu lời đọc vào đúng cảnh của nó, rồi trộn với nhạc nền và phụ đề."""
import json, subprocess
SCENE, FADE = 5.4, 0.5
STEP = SCENE - FADE
LEAD = 0.3
N = 6
meta = json.load(open("loi.json", encoding="utf-8"))
lines = meta["lines"]
TOTAL = round(STEP * (N - 1) + SCENE, 3)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", "tam.mp4", "-i", "loi.mp3", "-i", "nhac.wav"]
fc = ["[0:v]subtitles=phu_de.ass[v]"]
labels = []
for k, ln in enumerate(lines):
    d = int((STEP * k + LEAD) * 1000)
    fc.append(f"[1:a]atrim=start={ln['start']}:end={ln['end']},asetpts=PTS-STARTPTS,adelay={d}|{d}[l{k}]")
    labels.append(f"[l{k}]")
fc.append("".join(labels) + f"amix=inputs={len(lines)}:normalize=0:dropout_transition=0[voice]")
fc.append("[voice][2:a]amix=inputs=2:weights=1 0.45:normalize=0:dropout_transition=0,apad,atrim=duration=" + str(TOTAL) + "[a]")
cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
        "-t", str(TOTAL), "video_v2.mp4"]
subprocess.run(cmd, check=True)
print("xong video_v2.mp4", TOTAL)
