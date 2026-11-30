#!/bin/bash
set -euo pipefail
source /home/icasula/e2-ouncevk-va-reserve-06d7dbd/env.sh
cd "$TASK_ROOT"
mkdir -p evidence
flags=(-std=c11 -D_GNU_SOURCE -DHAVE_ENDIAN_H -DHAVE_STRUCT_TIMESPEC -DHAVE_TIMESPEC_GET -DHAVE___BUILTIN_CLZ -DHAVE___BUILTIN_CLZLL -Isrc/src -Isrc/include)
gcc "${flags[@]}" -fsanitize=address,undefined -g tests/va-reserve.c src/src/util/vma.c -o tests/va-reserve-asan
ASAN_OPTIONS=detect_leaks=1 tests/va-reserve-asan > evidence/allocator-asan.log 2>&1
gcc "${flags[@]}" -O2 tests/va-reserve.c src/src/util/vma.c -o tests/va-reserve
tests/va-reserve > evidence/allocator.log
