#!/usr/bin/env bash
# Render build script.
# 1. Install the Python packages.
# 2. Swap OpenCV (used by the OCR engine) for its "headless" version: servers have no
#    screen/graphics libraries, and the normal version would crash looking for them.
set -o errexit
pip install -r requirements.txt
pip install --no-deps --force-reinstall opencv-python-headless==5.1.0.95
