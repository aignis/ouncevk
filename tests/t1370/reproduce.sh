#!/bin/bash
set -euo pipefail
source /home/icasula/e2-ouncevk-va-reserve-06d7dbd/env.sh
cd "$TASK_ROOT"
mkdir -p t1370/evidence
ninja -C src/build/native-headless -j6 src/util/libmesa_util.a
bash scripts/package-vulkan.sh "$TASK_ROOT/t1370/package/portlibs/switch2"
python3 src/tests/t1370/link.py
python3 src/tests/t1370/cache-test.py
python3 src/tests/t1370/verify.py
