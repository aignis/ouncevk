#!/bin/bash
set -eu
source /home/icasula/e2-ouncevk-va-reserve-06d7dbd/env.sh
export CARGO_TARGET_DIR="$TASK_ROOT/cargo-target"
cargo install --locked bindgen-cli cbindgen --jobs 6
