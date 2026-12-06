-- Pin the default explicitly: Lmod's version ordering would otherwise pick
-- "2026-beta" (2026 > 26.x). The beta is load-on-demand only.
module_version("nvhpc/26.9", "default")
