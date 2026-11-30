#!/bin/bash
set -euo pipefail
source /home/icasula/e2-ouncevk-va-reserve-06d7dbd/env.sh
cd "$TASK_ROOT"
mkdir -p t1370-recovery/evidence
ninja -C src/build/native-headless -j6 src/nouveau/vulkan/libnvk.a src/nouveau/vulkan/libnvk_native_map.a > t1370-recovery/evidence/build.log 2>&1
bash src/tests/t1370-recovery/package.sh "$TASK_ROOT/t1370-recovery/package/portlibs/switch2" > t1370-recovery/evidence/package.log 2>&1
python3 src/tests/t1370-recovery/test.py
python3 src/tests/t1370-recovery/link.py
python3 src/tests/t1370-recovery/verify.py
