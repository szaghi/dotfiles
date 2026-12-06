whatis("NVIDIA HPC SDK 26.11ng-beta (LLVM/flang-based nvfortran, BETA)")

help([[
NVIDIA HPC SDK 26.11ng-beta — installed at /opt/nvidia/hpc_sdk/Linux_x86_64/26.11ng-beta
Next-generation toolchain: nvfortran drives the LLVM flang (f18) front end
(FIR/HLFIR, flang-rt runtime), LLVM 24.0.0git; bundled CUDA 13.4, HPC-X Open MPI.
Sets CC=nvc, CXX=nvc++, FC=nvfortran.

BETA, load on demand only. NOT ABI-compatible with classic nvfortran 26.9:
.mod files and the Fortran runtime differ, so anything built with 26.9
(HDF5 Fortran modules above all) must be rebuilt with this compiler. Keep it
out of the ADAM/HDF5 varsets. CUDA 13.4 device code does not run on medooza
(node driver caps at CUDA 12.9).

The root is the real directory, not the Linux_x86_64/2026 symlink, which the
installer repointed to this release.

WSL2-only MPI/UCX workarounds, same as nvhpc/26.9 (see its help); never copy
them into a cluster job script.
]])

local root = "/opt/nvidia/hpc_sdk/Linux_x86_64/26.11ng-beta"

family("compiler")

if not isDir(root) then
  LmodError("NVIDIA HPC SDK 26.11ng-beta not found at " .. root)
end

setenv("NVHPC_ROOT", root)

prepend_path("PATH",            pathJoin(root, "compilers/bin"))
prepend_path("PATH",            pathJoin(root, "comm_libs/mpi/bin"))
prepend_path("LD_LIBRARY_PATH", pathJoin(root, "compilers/lib"))
prepend_path("LD_LIBRARY_PATH", "/usr/lib/wsl/lib")

-- WSL2-only MPI/UCX workarounds (copied from nvhpc/26.9) — NOT for clusters.
setenv("UCX_MEMTYPE_CACHE",          "n")    -- WSL memtype detection unreliable
setenv("UCX_RNDV_THRESH",            "inf")  -- issue #12: force eager, no device-mem rendezvous
setenv("UCX_TLS",                    "^cma") -- WSL CMA same-node shmem broken
setenv("OMPI_MCA_pml",               "ucx")  -- select UCX point-to-point layer
setenv("OMPI_MCA_coll_hcoll_enable", "0")    -- hcoll offload needs absent IB HW
set_alias("mpirun", "mpirun --mca pml ucx -x UCX_TLS=^cma -x OMPI_MCA_coll_hcoll_enable=0")

setenv("CC",  "nvc")
setenv("CXX", "nvc++")
setenv("FC",  "nvfortran")
setenv("F77", "nvfortran")
setenv("F90", "nvfortran")
