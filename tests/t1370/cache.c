#include <assert.h>
#include <string.h>
#include <stdio.h>
#include "util/disk_cache.h"
#include "util/disk_cache_store.h"
static disk_cache_put_cb put_cb;
static disk_cache_get_cb get_cb;
/* Test adapter captures the real store callbacks, without a GPU device. */
void disk_cache_set_callbacks(struct disk_cache *cache, disk_cache_put_cb put,
 disk_cache_get_cb get) { put_cb=put; get_cb=get; }
int main(void) {
 unsigned char key[CACHE_KEY_SIZE]={0x13,0x70};
 const char value[]="T1370 real Horizon cache roundtrip";
 char buffer[128]={0};
 disk_cache_store_init(NULL,16*1024*1024,"T1370",5);
 assert(put_cb && get_cb);
 put_cb(key,sizeof(key),value,sizeof(value));
 assert(get_cb(key,sizeof(key),buffer,sizeof(buffer))==sizeof(value));
 assert(!memcmp(value,buffer,sizeof(value)));
 disk_cache_store_fini();
 put_cb=NULL; get_cb=NULL;
 disk_cache_store_init(NULL,16*1024*1024,"T1370",5);
 assert(put_cb && get_cb);
 memset(buffer,0,sizeof(buffer));
 assert(get_cb(key,sizeof(key),buffer,sizeof(buffer))==sizeof(value));
 assert(!memcmp(value,buffer,sizeof(value)));
 disk_cache_store_fini();
 puts("PASS: upstream store writes, closes, reopens and reads exact payload");
}
