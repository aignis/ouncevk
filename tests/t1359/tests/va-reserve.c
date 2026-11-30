#include <assert.h>
#include <stdio.h>
#include "nouveau/vulkan/nvkmd/nvgpu/nvkmd_nvgpu_native_va_reserve.h"
static void check(uint64_t base, uint64_t size, uint64_t lo, uint64_t hi, bool high) {
 struct util_vma_heap h;
 util_vma_heap_init(&h, base, size); h.alloc_high = high;
 uint64_t a, b;
 assert(nvkmd_nvgpu_native_va_reserve_fixed(&h, base, size, &a, &b));
 assert(a == lo && b == hi);
 assert(h.free_size == size - (hi-lo));
 if (hi > lo) assert(!util_vma_heap_alloc_addr(&h, lo, hi-lo));
 uint64_t addr[4096]; unsigned n = 0;
 while (n < 4096 && (addr[n] = util_vma_heap_alloc(&h, 0x10000, 0x10000))) {
  assert(addr[n] >= base && addr[n]+0x10000 <= base+size);
  assert(addr[n]+0x10000 <= 0xfe000000 || addr[n] >= 0x100000000); n++;
 }
 assert(n < 4096);
 for (unsigned i=0; i<n; i++) util_vma_heap_free(&h, addr[i], 0x10000);
 if (hi > lo) assert(!util_vma_heap_alloc_addr(&h, lo, hi-lo));
 util_vma_heap_finish(&h);
}
int main(void) {
 for (unsigned high=0;high<2;high++) {
  check(0xfd000000,0x4000000,0xfe000000,0x100000000,high);
  check(0xfd000000,0x2000000,0xfe000000,0xff000000,high);
  check(0xff000000,0x2000000,0xff000000,0x100000000,high);
  check(0xfe800000,0x100000,0xfe800000,0xfe900000,high);
  check(0xfd000000,0x1000000,0,0,high);
  check(0x100000000,0x1000000,0,0,high);
  check(0xfe000000,0x2000000,0xfe000000,0x100000000,high);
 }
 struct util_vma_heap h; uint64_t a,b;
 util_vma_heap_init(&h,0xfd000000,0x4000000);
 assert(util_vma_heap_alloc_addr(&h,0xfe000000,0x10000));
 assert(!nvkmd_nvgpu_native_va_reserve_fixed(&h,0xfd000000,0x4000000,&a,&b));
 assert(!nvkmd_nvgpu_native_va_reserve_fixed(&h,UINT64_MAX-3,8,&a,&b));
 util_vma_heap_finish(&h);
 puts("PASS: 14 intersection/direction cases; reserve conflict; overflow; allocation and free retain exclusion");
}
