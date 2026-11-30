#!/bin/bash
set -euo pipefail
CROSS_BUILD="$SRC/build/native-headless"
archives=(
    src/nouveau/vulkan/libnvk.a
    src/nouveau/compiler/libnak.a
    src/nouveau/compiler/libnak_rs.a
    src/compiler/rust/libcompiler_c_helpers.a
    src/nouveau/nil/libnil.a
    src/nouveau/nil/liblibnil_format_table.a
    src/nouveau/headers/libnvidia_headers_c.a
    src/nouveau/mme/libnouveau_mme.a
    src/nouveau/winsys/libnouveau_ws.a
    src/compiler/spirv/libvtn.a
    src/compiler/nir/libnir.a
    src/compiler/libcompiler.a
    src/vulkan/util/libvulkan_util.a
    src/util/libxmlconfig.a
    src/util/libmesa_util.a
    src/util/libmesa_util_simd.a
    src/util/blake3/libblake3.a
    src/c11/impl/libmesa_util_c11.a
)

if [[ -n "$NVK_LIBOUNCE_NX" ]]; then
    archives+=(src/nouveau/vulkan/libnvk_native_map.a)
fi

ninja -C "$CROSS_BUILD" -j 6 "${archives[@]}"
