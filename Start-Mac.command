#!/bin/zsh
cd "$(dirname "$0")" || exit 1
export PYTHONUTF8=1
python3.12 start.py || { echo "Check Python 3.12 and the installation log. / 请核对 Python 3.12 和安装日志"; read -r; exit 1; }
