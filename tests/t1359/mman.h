/* Build declarations only. Horizon disk cache creation bypasses mmap in
 * upstream disk_cache.c. No mapping implementation or physical allocation. */
#ifndef T1359_SYS_MMAN_H
#define T1359_SYS_MMAN_H
#include <stddef.h>
#include <sys/types.h>
#define PROT_READ 1
#define PROT_WRITE 2
#define MAP_SHARED 1
#define MAP_FIXED 0x10
#define MAP_FAILED ((void *)-1)
void *mmap(void *, size_t, int, int, int, off_t);
int munmap(void *, size_t);
#endif
