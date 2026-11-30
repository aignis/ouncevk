export TASK_ROOT=/home/icasula/e2-ouncevk-va-reserve-06d7dbd
export TMPDIR="$TASK_ROOT/tmp" XDG_CACHE_HOME="$TASK_ROOT/cache" PIP_CACHE_DIR="$TASK_ROOT/cache/pip" CARGO_HOME="$TASK_ROOT/cargo" RUSTUP_HOME="$TASK_ROOT/rustup"
export PATH="$TASK_ROOT/venv/bin:$TASK_ROOT/cargo/bin:$TASK_ROOT/src/build/host-tools/bin:$PATH"
export SRC="$TASK_ROOT/src" NVK_LIBOUNCE_NX=/opt/devkitpro/libounce
export RUST_NIGHTLY=nightly-2026-07-02

export PATH="$TASK_ROOT/deps/usr/bin:$PATH"
export LD_LIBRARY_PATH="$TASK_ROOT/deps/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
export PKG_CONFIG_PATH="$TASK_ROOT/pkgconfig:$TASK_ROOT/deps/usr/lib/x86_64-linux-gnu/pkgconfig:$TASK_ROOT/deps/usr/share/pkgconfig"
export BISON_PKGDATADIR="$TASK_ROOT/deps/usr/share/bison"
export LIBCLANG_PATH="/usr/lib/llvm-19/lib"
export CARGO_TARGET_DIR="$TASK_ROOT/cargo-target"
export XDG_CONFIG_HOME="$TASK_ROOT/config" XDG_DATA_HOME="$TASK_ROOT/data"

export LIBRARY_PATH="$TASK_ROOT/deps/usr/lib/llvm-19/lib:$TASK_ROOT/deps/usr/lib/x86_64-linux-gnu:${LIBRARY_PATH:-}"
export CPLUS_INCLUDE_PATH="$TASK_ROOT/deps/usr/lib/llvm-19/include:${CPLUS_INCLUDE_PATH:-}"
