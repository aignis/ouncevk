#!/bin/bash
# T1359: resume preserved local environment; never installs globally.
set -euo pipefail
source /home/icasula/e2-ouncevk-va-reserve-06d7dbd/env.sh
cd "$TASK_ROOT"
python3 download-debs.py
python3 prepare-local.py
mkdir -p cross-lib
/opt/devkitpro/devkitA64/bin/aarch64-none-elf-ar rcs cross-lib/libdl.a
bash tests/run.sh
bash build-sysroot.sh
bash scripts/build-host-tools.sh
bash scripts/configure-native-headless.sh
bash scripts/package-vulkan.sh "$TASK_ROOT/package/portlibs/switch2"
python3 verify.py
