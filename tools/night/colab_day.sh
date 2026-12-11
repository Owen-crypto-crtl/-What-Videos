#!/bin/bash
# Colab day job: Blender 5.3.1 install (background) + narrator voices
cd /content
N=https://ntfy.sh/whatstories4u-cb-91x7
curl -s -d "day job start $(nvidia-smi --query-gpu=name,driver_version --format=csv,noheader)" $N >/dev/null
( [ -x /content/blender/blender ] || (wget -q https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz -O b.tar.xz && tar xf b.tar.xz && mv blender-5.3.1-linux-x64 blender && rm -f b.tar.xz); curl -s -d "BLENDER $(/content/blender/blender -v 2>&1 | head -1)" $N >/dev/null ) &
pip -q install chatterbox-tts > /content/pip.log 2>&1
curl -s -d "pip done $(tail -c 300 /content/pip.log)" $N >/dev/null
wget -q https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/tools/night/voice_job3.py -O /content/voice_job3.py
python /content/voice_job3.py assets/scripts/patrick_voice_jobs.json > /content/v3.log 2>&1
wait
