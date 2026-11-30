/* SPDX-License-Identifier: MIT */
#ifndef NVKMD_NVGPU_NATIVE_VA_RESERVE_H
#define NVKMD_NVGPU_NATIVE_VA_RESERVE_H

#include "util/vma.h"

/* Reserve only the intersection with the common heap.  The owner keeps
 * this allocation until util_vma_heap_finish; consumers must not free it. */
static inline bool
nvkmd_nvgpu_native_va_reserve_fixed(struct util_vma_heap *heap,
                                   uint64_t start, uint64_t size,
                                   uint64_t *reserved_start,
                                   uint64_t *reserved_end)
{
   *reserved_start = *reserved_end = 0;
   if (size > UINT64_MAX - start)
      return false;
   const uint64_t low = start > UINT64_C(0xfe000000) ?
      start : UINT64_C(0xfe000000);
   const uint64_t end = start + size;
   const uint64_t high = end < UINT64_C(0x100000000) ?
      end : UINT64_C(0x100000000);
   if (low >= high)
      return true;
   *reserved_start = low;
   *reserved_end = high;
   return util_vma_heap_alloc_addr(heap, low, high - low);
}

#endif
