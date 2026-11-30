#!/bin/bash
set -eu
source /home/icasula/e2-ouncevk-va-reserve-06d7dbd/env.sh
python3 -m venv "$TASK_ROOT/venv" > "$TASK_ROOT/python-setup.log" 2>&1 || true
curl -fsSL https://sh.rustup.rs -o "$TASK_ROOT/rustup-init.sh"
sh "$TASK_ROOT/rustup-init.sh" -y --no-modify-path --profile minimal --default-toolchain "$RUST_NIGHTLY" --component rust-src,rustfmt > "$TASK_ROOT/rust-setup.log" 2>&1
