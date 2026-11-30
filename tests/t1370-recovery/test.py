from pathlib import Path
import subprocess, os, json, hashlib
r=Path(__file__).resolve().parents[2]; n=r/'src/nouveau/vulkan/nvkmd/nvgpu'
root=r.parent; out=root/'t1370-recovery/evidence'; out.mkdir(parents=True,exist_ok=True)
def function(text,name):
 p=text.index('\n'+name+'('); start=text.rfind('\n',0,p-1)+1
 a=text.index('{',p);level=1;b=a+1
 while level:
  level+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[start:b]+'\n'
dis=(n/'nvkmd_nvgpu_discovery.c').read_text(); chunk=(n/'nvkmd_nvgpu_native_chunked.c').read_text()
def struct(text,name):
 a=text.index('struct '+name+' {'); b=text.index('\n};',a)+3
 return text[a:b]
budget=struct((n/'nvkmd_nvgpu_discovery.h').read_text(),'nvkmd_nvgpu_native_budget_snapshot')
stats=struct((n/'nvkmd_nvgpu_native_device_owner.h').read_text(),'nvkmd_nvgpu_native_submit_stats')
preamble=r"""
#include <ouncevk/recovery.h>
#include <assert.h>
typedef unsigned Result;
#include <pthread.h>
#include <string.h>
#include <stdio.h>
#include <stdlib.h>
#include <util/list.h>
_Static_assert(sizeof(struct ouncevk_recovery_snapshot_v1)==224, "ABI v1");
struct arena { uint64_t length,cursor,reused_bytes,live; unsigned live_records; bool retiring; };
struct backing { unsigned maps; bool ready; unsigned result; };
struct nvkmd_nvgpu_native_chunk {
 struct nvkmd_nvgpu_native_chunk *next; void *allocation; struct backing backing;
 uint64_t stranded_va;
};
struct nvkmd_nvgpu_native_chunked_mem { struct list_head link; unsigned chunk_count; };
struct nvkmd_nvgpu_native_segment {
 bool failed, ready, release_pending, alias_ready; unsigned kind;
 void *cpu_allocation; uint64_t length_B; struct arena arena;
 struct backing backing; struct {bool mapped;} alias_map,map;
 struct {uint64_t start;} alias_lease,lease;
 uint64_t allocation_B,release_flush;
};
enum { NVKMD_NVGPU_SEGMENT_UNCACHED, NVKMD_NVGPU_SEGMENT_CACHED, NVKMD_NVGPU_SEGMENT_READBACK };
#define NVKMD_NVGPU_NATIVE_CHUNK_B (4ull*1024*1024)
#define NATIVE_CHUNK_ALIGN_B (64ull*1024)
#define NVKMD_NVGPU_BACKING_OK 0
#define align64(x,a) (((x)+(a)-1)&~((a)-1))
#define mesa_loge(...) ((void)0)
"""
owner=r"""
struct nvkmd_nvgpu_native_device_owner {
 struct arena arena; unsigned segment_count;
 struct nvkmd_nvgpu_native_segment segments[4];
 struct nvkmd_nvgpu_native_submit_stats stats;
 unsigned active_devices,active_vas,inflight_submissions,peak_inflight_submissions;
 uint64_t last_mem_request_B,last_va_request_B,gsv_event_wait_ticks;
 int last_mem_result,last_va_result;
 bool gsv_event_tested,kind_alias_ready;
 unsigned gsv_event_status[11],gsv_event_arms,gsv_event_wakes,gsv_event_timeouts,gsv_event_failures;
 struct nvkmd_nvgpu_native_chunk *free_chunks,*stranded_chunks;
 unsigned free_chunk_count; struct list_head chunked_mems; bool chunked_ready;
 void *runtime; int slot,va_heap; unsigned releases_waiting;
};
static struct nvkmd_nvgpu_native_device_owner native_device;
static pthread_mutex_t lock=PTHREAD_MUTEX_INITIALIZER;
static bool usable=true;
static bool native_device_usable(void) { return usable; }
static bool nvkmd_nvgpu_native_owner_lock(void *d) { (void)d;return !pthread_mutex_lock(&lock); }
static void nvkmd_nvgpu_native_owner_unlock(void *d) { (void)d;assert(!pthread_mutex_unlock(&lock)); }
static uint64_t nvkmd_nvgpu_native_arena_live_bytes(const struct arena *a) { return a->live; }
static void nvkmd_nvgpu_native_heap_query(uint64_t *t,uint64_t *f) { *t=12345678;*f=7654321; }
static unsigned prepare_error,release_error;
static bool held;
static unsigned nvkmd_nvgpu_native_backing_prepare(struct backing *b,void *r,uintptr_t cpu,uint64_t len,bool c) {
 (void)r;(void)cpu;(void)len;(void)c;b->ready=!prepare_error;b->result=prepare_error;return prepare_error;
}
static bool nvkmd_nvgpu_native_backing_held(struct backing *b) { (void)b;return held; }
static unsigned nvkmd_nvgpu_native_backing_release(struct backing *b,void *r,void *s) {
 (void)b;(void)r;(void)s;return release_error;
}
"""
segment_helpers=r"""
#define NVKMD_NVGPU_NATIVE_MAP_OK 0
static unsigned nvkmd_nvgpu_native_map_unmap(void *m,void *r,void *b,void *s) {
 (void)m;(void)r;(void)b;(void)s;return release_error;
}
static void util_vma_heap_free(void *h,uint64_t a,uint64_t n) { (void)h;(void)a;(void)n; }
static void nvkmd_nvgpu_native_arena_finish(struct arena *a) { memset(a,0,sizeof(*a)); }
"""
funcs=''.join(function(chunk,k) for k in ['native_chunk_set_aside','native_chunk_strand','native_chunk_take','native_chunk_release','nvkmd_nvgpu_native_chunk_snapshot'])
funcs=segment_helpers+function((n/'nvkmd_nvgpu_native_device_owner.c').read_text(),'native_owner_release_segment')+funcs
funcs+=function(dis,'native_budget_snapshot_locked')+function(dis,'nvkmd_nvgpu_native_budget_snapshot')+function(dis,'ouncevk_native_recovery_snapshot')
main=r"""
static void *writer(void *unused) {
 (void)unused;
 for(unsigned i=0;i<40000;i++) {
  pthread_mutex_lock(&lock);
  native_device.stats.chunks_registered=i;
  native_device.stats.chunks_released=i/2;
  native_device.stats.chunk_failures=i/3;
  native_device.free_chunk_count=i%33;
  native_device.arena.live=i;
  native_device.arena.length=i+4096;
  pthread_mutex_unlock(&lock);
 }
 return NULL;
}
int main(void) {
 struct nvkmd_nvgpu_native_device_owner *d=&native_device;
 const uint64_t C=NVKMD_NVGPU_NATIVE_CHUNK_B, A=C+NATIVE_CHUNK_ALIGN_B;
 struct ouncevk_recovery_snapshot_v1 s;
 unsigned char buf[240], expected[240];memset(buf,0xa5,sizeof(buf));memcpy(expected,buf,sizeof(buf));
 assert(!ouncevk_native_recovery_snapshot(2,sizeof(buf),buf));
 assert(!ouncevk_native_recovery_snapshot(1,223,buf));
 assert(!ouncevk_native_recovery_snapshot(1,224,NULL));
 usable=false;assert(!ouncevk_native_recovery_snapshot(1,224,buf));usable=true;
 assert(!memcmp(buf,expected,sizeof(buf)));
 assert(ouncevk_native_recovery_snapshot(1,sizeof(buf),buf));
 assert(!memcmp(buf+224,expected+224,16));
 assert(((struct ouncevk_recovery_snapshot_v1 *)buf)->size==224);
 struct nvkmd_nvgpu_native_chunk *c=native_chunk_take(d);assert(c);
 assert(d->stats.chunks_registered==1 && d->stats.chunks_heap_allocated_B==A);
 release_error=1; assert(!native_chunk_release(d,c));
 assert(d->stranded_chunks==c && d->stats.chunk_failures==1 && !d->stats.chunks_heap_returned_B);
 assert(ouncevk_native_recovery_snapshot(1,sizeof(s),&s));
 assert(s.chunks_retained==1 && s.chunks_retained_B==C && s.chunk_failures_B==C);
 d->stranded_chunks=NULL;release_error=0;assert(native_chunk_release(d,c));
 assert(d->stats.chunks_heap_returned_B==A && d->stats.chunks_released==1);
 prepare_error=1;held=false;assert(!native_chunk_take(d));
 assert(d->stats.chunks_heap_allocated_B==2*A && d->stats.chunks_heap_returned_B==2*A);
 held=true;assert(!native_chunk_take(d));assert(d->stranded_chunks);
 assert(ouncevk_native_recovery_snapshot(1,sizeof(s),&s));assert(s.chunks_retained==1);
 c=d->stranded_chunks;d->stranded_chunks=NULL;release_error=0;assert(native_chunk_release(d,c));
 struct nvkmd_nvgpu_native_segment seg={
 .ready=true,.cpu_allocation=malloc(500),.length_B=400,.allocation_B=500,
 .backing.maps=0,.release_pending=true,.release_flush=0
 };
 d->releases_waiting=1;held=true;release_error=1;
 assert(!native_owner_release_segment(d,&seg));
 assert(seg.failed && seg.cpu_allocation && !d->stats.segments_returned_B);
 assert(!d->releases_waiting);
 release_error=0;assert(native_owner_release_segment(d,&seg));
 assert(!seg.cpu_allocation && d->stats.segments_returned_B==400 &&
        d->stats.segments_heap_returned_B==500 && d->stats.segments_released==1);
 struct nvkmd_nvgpu_native_chunked_mem m={.chunk_count=3};
 list_inithead(&d->chunked_mems);list_addtail(&m.link,&d->chunked_mems);d->chunked_ready=true;
 d->free_chunk_count=2;d->arena.length=100;d->arena.live=25;
 d->segment_count=3;
 d->segments[0]=(struct nvkmd_nvgpu_native_segment){.ready=true,.cpu_allocation=&m,.length_B=200,.backing.maps=1};
 d->segments[1]=(struct nvkmd_nvgpu_native_segment){.failed=true,.cpu_allocation=&m,.length_B=300};
 d->segments[2]=(struct nvkmd_nvgpu_native_segment){.ready=true,.cpu_allocation=&m,.length_B=400,.kind=NVKMD_NVGPU_SEGMENT_READBACK,.arena.live=40,.arena.live_records=1};
 assert(ouncevk_native_recovery_snapshot(1,sizeof(s),&s));
 assert(s.segments_live_B==65 && s.segments_backing_B==1000 && s.segments_cached_B==200 && s.segments_retained_B==300);
 assert(s.live_B==65+3*C && s.cached_B==200+2*C);
 assert(s.heap_total_B==12345678 && s.heap_free_B==7654321);
 pthread_t thread;assert(!pthread_create(&thread,NULL,writer,NULL));
 for(unsigned i=0;i<40000;i++) {
  assert(ouncevk_native_recovery_snapshot(1,sizeof(s),&s));
  assert(s.chunks_registered_B==s.chunks_registered*C);
  assert(s.chunks_released_B==s.chunks_released*C);
  assert(s.chunk_failures_B==s.chunk_failures*C);
  assert(s.chunks_backing_B==s.chunks_live_B+s.chunks_cached_B+s.chunks_retained_B);
  assert(s.backing_B==s.segments_backing_B+s.chunks_backing_B);
  assert(s.live_B==s.segments_live_B+s.chunks_live_B);
  struct nvkmd_nvgpu_native_budget_snapshot old;
  assert(nvkmd_nvgpu_native_budget_snapshot(&old));
 }
 assert(!pthread_join(thread,NULL));
 puts("PASS ABI, negative queries, canaries, registration/release failures, retained/cache/live gauges, 40000 concurrent snapshots");
}
"""
source=out/'snapshot-test.c';source.write_text(preamble+budget+stats+owner+funcs+main)
flags=['-std=gnu11','-g','-pthread','-I'+str(r/'include'),'-I'+str(r/'src')]
runs={}
for name,compiler,extra,runner in [('host','gcc',['-fsanitize=address,undefined'],[]),('qemu','aarch64-linux-gnu-gcc',['-static'],['/usr/bin/qemu-aarch64-static'])]:
 exe=out/('test-'+name)
 args=[compiler,*flags,*extra,str(source),'-o',str(exe)]
 p=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);(out/(name+'-compile.log')).write_text(p.stdout);assert p.returncode==0,p.stdout
 p=subprocess.run([*runner,str(exe)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);(out/(name+'.log')).write_text(p.stdout);assert p.returncode==0,p.stdout
 runs[name]=p.stdout.strip();print(name,p.stdout.strip())
(out/'tests.json').write_text(json.dumps(runs,indent=2)+'\n')
