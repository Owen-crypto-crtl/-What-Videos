#!/bin/bash
cd /content
python -c "import chatterbox" 2>/dev/null || pip -q install chatterbox-tts > /content/pip_f.log 2>&1
pip uninstall -y torchvision torchcodec > /dev/null 2>&1
rm -rf /content/vj3
wget -q https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/tools/night/voice_job3.py -O /content/voice_job3.py
python /content/voice_job3.py assets/scripts/patrick_fable_jobs.json > /content/vf.log 2>&1
