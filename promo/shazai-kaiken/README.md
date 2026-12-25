# 謝罪会見の動画の素材
- `vid/` 動画を作る台本（プログラム）、画像、字幕、音。`irodori/out/` 声の素材（wav）。
- 会見の部屋の3Dコマ（`vid/fr/`、約216MB）は大きいので入れていない。`vid/run.py` で書き出し直せる。
- 必要なもの：Python（bpy 5.0.1・numpy・pillow・soundfile）、ffmpeg、Node + Playwright。
## 作り直す順番（`vid/` の中で）
1. `LL='ひとりで……|十分ですよね？' node ov6.cjs` 字幕
2. `python3 snd.py` → `ffmpeg -y -i k_raw.wav -af "loudnorm=I=-15.5:TP=-3:LRA=11" -ar 48000 k.wav` 音
3. `python3 run.py 0 1 - fr 85 32` 部屋の3Dコマ（時間がかかる）
4. `bash fin.sh` 組み立て → `shazai.mp4`
- `kansei.mp4` 完成した動画（高画質）。

## 権利について
このフォルダの絵（おばけ・時計のアイコンを含む）、声、音、動画は、リポジトリのMITライセンスの対象外です。無断での転用はご遠慮ください。
フォント（Noto Sans JP、Rounded M+ 1c）は SIL Open Font License 1.1 で、それぞれの作者のものです。
