#include <ouncevk/recovery.h>
_Static_assert(sizeof(struct ouncevk_recovery_snapshot_v1) == 224, "v1 ABI");
/* Link-only: force the additive API and legacy entry point to resolve. */
struct nvkmd_nvgpu_native_budget_snapshot;
extern bool nvkmd_nvgpu_native_budget_snapshot(struct nvkmd_nvgpu_native_budget_snapshot *);
__attribute__((used)) bool recovery_link_probe(void) {
 struct ouncevk_recovery_snapshot_v1 s;
 return ouncevk_native_recovery_snapshot(1, sizeof(s), &s) |
        nvkmd_nvgpu_native_budget_snapshot(0);
}
