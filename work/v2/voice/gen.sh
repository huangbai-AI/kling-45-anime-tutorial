set -e
p=$(cat 项目)
: "${VOICE_REFERENCE:?请设置你已授权的参考声音节点}"
export VOICE_REFERENCE
ref=$(python3 -c "import json;print(json.load(open('参考.json'))['nodeKey'])")
idx=$1
label=${2:-$1}
txt=$(python3 -c "import json;print(json.load(open('prompts.json'))[$idx-1]['prompt'])")
mkdir -p "$label"
cd "$label"
if [ -e retry.txt ]; then txt=$(cat retry.txt); fi
printf '%s' "$txt" > 提示词.txt
[ -f 新建.json ] || libtv node --x "${3:-2100}" --y "$((($idx-1)*340))" create "黄白·平静讲解$label" -p "$p" -t audio --left "$ref" -s 'model=Seed Audio 1.5' -s scene=Text-to-Speech -s speech_rate="${4:-0}" -s expression=平静 -s language=zh --prompt "$txt" > 新建.json
id=$(python3 -c "import json;print(json.load(open('新建.json'))['newNodeKey'])")
libtv node "$id" -p "$p" > 待发.json
python3 - "$ref" <<'PY'
import json,sys
a=json.load(open('待发.json'))['data']['params']
print(a['prompt'],a['advancedSettings'],a['audioListOrder'])
assert a['audioListOrder']==[sys.argv[1]] and a['scene']=='Text-to-Speech' and a['count']==1
PY
[ -f 生成.json ] || libtv node "$id" -p "$p" --run > 生成.json
libtv download -p "$p" -n "$id" --watermark false -o 原始 > 下载.json
ffmpeg -v error -i 原始/*.wav -ar 24000 -ac 1 -y raw.wav
ffprobe -v error -show_entries format=duration -of csv=p=0 raw.wav
