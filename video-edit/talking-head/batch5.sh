cd /tmp/claude-0/-home-user-Claude/7b15c679-4c9f-5d98-8126-09ffb2b5e26d/scratchpad/th
curl -sS -L -o v/a1931.MP4 "https://drive.usercontent.google.com/download?id=1lTufRW_usNIbeLG826FqL_sSsrdhSn_A&export=download&confirm=t" &
curl -sS -L -o v/b1349.MOV "https://drive.usercontent.google.com/download?id=1Kj8E_u17ZoU41wjYfIY326A55ZYMSwNp&export=download&confirm=t" &
wait; ls -la v/a1931.MP4 v/b1349.MOV
python3 -I render_take.py cfg1931.json 2>&1 | grep -E "sync|keep|master|DONE|Error|Traceback"
rm -f v/a1931.MP4 v/b1349.MOV v/A_1931.wav v/B_1931.wav v/sh_1931_*.mp4
