#!/bin/bash
cd /content
pip -q install chatterbox-tts demucs > /content/pip_ovc.log 2>&1
pip uninstall -y torchvision torchcodec > /dev/null 2>&1
wget -q https://raw.githubusercontent.com/Owen-crypto-crtl/-What-Videos/main/tools/night/owen_vc.py -O /content/owen_vc.py
python /content/owen_vc.py > /content/ovc.log 2>&1
