# Giọng kể đã chốt (28/11/2026)

**Giọng: Đức Trí** — nam, miền Nam, phong cách "đọc truyện".
Engine: **VieNeu-TTS v3 Turbo** (package `vieneu`, Apache-2.0, chạy CPU, không cần torch/GPU).
Mẫu đã duyệt: `giong-da-chon/duc-tri.wav` (đọc đoạn mở đầu kịch bản "Ở hiền").

> Thay cho lựa chọn trước đó (NamMinh – Edge TTS), vì Edge TTS không có giọng nam kể chuyện đủ năng lượng.

## Cài đặt

```
pip install vieneu
```

## Dùng trong code

```python
from vieneu import Vieneu

tts = Vieneu()  # tự chọn CPU (ONNX) khi máy không có GPU
audio = tts.infer(text, voice="Đức Trí")
tts.save(audio, "out.wav")
```

- Output 48kHz. Lần chạy đầu sẽ tải model về cache (~vài trăm MB), các lần sau chạy local không cần mạng.
- Không có tham số chỉnh tốc độ đọc trực tiếp trong `infer()`. Muốn đọc chậm/nhanh hơn: hậu xử lý bằng `librosa.effects.time_stretch(y, rate=...)` (rate <1 = chậm hơn, giữ nguyên cao độ). Ví dụ đã thử: `rate=0.88` → chậm hơn gốc ~12%.
- Danh sách đầy đủ giọng (`tts.list_preset_voices()`), mẫu nghe thử các giọng khác: xem `nghe-thu-vieneu-nam-ke-chuyen/`, `nghe-thu-vieneu-nam-khac/`.

## Việc còn lại nếu cần

- [ ] Chốt tốc độ đọc chuẩn (rate time-stretch) cho giọng kể chuyện dài.
- [ ] Thử ghép giọng Đức Trí với bản dựng video thật (storyboard "Ở hiền").
