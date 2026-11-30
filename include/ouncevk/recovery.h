/* SPDX-License-Identifier: MIT */
#ifndef OUNCEVK_RECOVERY_H
#define OUNCEVK_RECOVERY_H
#include <stdbool.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
#define OUNCEVK_RECOVERY_VERSION 1u
#define OUNCEVK_RECOVERY_V1_SIZE 224u
/* v1: 224 bytes, header + 27 uint64_t fields. Per owner lifetime.
 * Existing event counters wrap at 32 bits; byte event totals wrap with them.
 * Owner state is coherent under its lock. Heap total/free are sequential
 * heapGetTotalSize/heapGetFreeSize observations, not an atomic heap pair;
 * unrelated malloc/free threads are not stopped. No GPU wait or trimming.
 * Scope: primary arena, owned segments/chunks; excludes imported pointers,
 * notifier, metadata and malloc overhead. live_B: unreleased arena slices
 * (including pinned work) plus whole live chunks. backing_B: held payload.
 * cached_B: empty reusable backing, NOT GPU-cacheable allocations.
 * retained_B: stranded/failed/pending backing, not memory returned.
 * Total returned payload = segments_returned_B + chunks_released_B.
 * segments_returned_B/chunks_released_B: payload successfully released and
 * freed. heap_returned_B: malloc request bytes including alignment padding,
 * NOT OS pages. heap_free_B reports the allocator's observed free capacity.
 * Failed counts are events, possibly repeated; failure bytes are event
 * bytes, NOT the retained-byte gauge. Partial failed registrations may be
 * retained/released without having incremented chunks_registered.
 * live/cached/retained are not a partition of segment backing: partially
 * occupied segments have spare capacity and retained segments can be live.
 */
struct ouncevk_recovery_snapshot_v1 {
   uint32_t version, size;
   uint64_t heap_total_B;
   uint64_t heap_free_B;
   uint64_t live_B;
   uint64_t backing_B;
   uint64_t cached_B;
   uint64_t retained_B;
   uint64_t segments_live_B;
   uint64_t segments_backing_B;
   uint64_t segments_cached_B;
   uint64_t segments_retained_B;
   uint64_t segments_returned_B;
   uint64_t chunks_registered;
   uint64_t chunks_released;
   uint64_t chunk_failures;
   uint64_t chunks_registered_B;
   uint64_t chunks_released_B;
   uint64_t chunk_failures_B;
   uint64_t chunks_live;
   uint64_t chunks_cached;
   uint64_t chunks_retained;
   uint64_t chunks_live_B;
   uint64_t chunks_cached_B;
   uint64_t chunks_retained_B;
   uint64_t chunks_backing_B;
   uint64_t chunks_heap_allocated_B;
   uint64_t chunks_heap_returned_B;
   uint64_t segments_heap_returned_B;
};
/* Exact query: struct ouncevk_recovery_snapshot_v1 s;
 * bool ok = ouncevk_native_recovery_snapshot(1, sizeof(s), &s);
 * version must be 1; size >= sizeof(v1). Writes exactly sizeof(v1), leaving
 * a larger buffer's tail unchanged. NULL/short/unknown/no ready device:
 * false, output untouched. No concurrent device setup/shutdown (same
 * lifecycle restriction as nvkmd_nvgpu_native_budget_snapshot).
 */
bool ouncevk_native_recovery_snapshot(uint32_t version, uint32_t size, void *out);
#ifdef __cplusplus
}
#endif
#endif
