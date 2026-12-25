# 宣伝動画（男の人版）

完成した動画：`mezamashi_promo.mp4`（33.5秒・1080x1080・24fps）
作り方のコツ：`NOUHAU.md`

## 直すとき
Python（numpy・scipy・Pillow）、ffmpeg、Playwright が必要。絵を描き直すときだけ Blender の bpy。

```bash
python restore.py
```
```bash
VO=C python c9.py vo/C12.wav out.mp4
```

- 字幕：`ov8.cjs`（本編と最後の画面）、`ov9.cjs`（その夜）。`node ov8.cjs` のように動かすと画像ができる。フォントは npm の noto-sans-jp を `../v/f/` に置く
- 動き：`mf.py`（本編）、`mfn.py`（その夜）。描き直しは `mr.py`・`mrn.py`
- 人物 `man.py`、部屋 `bed.py`
- せりふ：`vo/`（Irodori-TTS v5-Small）。`vo/voice_sample.wav` を `ref_wav` にすると同じ人の声になる
- 本編の音 `snd8.py` → `sm7C.wav`。「その夜」と読み上げは `c9.py` で足す
