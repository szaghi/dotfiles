whatis("LFortran 0.69.0-1421-g4c7b34fa2 (main at 4c7b34fa207d9c7dac7dce72e5c074d65571ed5c)")

help([[
LFortran built from a commit of its main: /opt/lfortran of the fortran-toolchains lfortran image
(local:lfortran-0.69-lite, versions.env LFORTRAN/LFORTRAN_COMMIT), copied out, so WSL and CI run the same binary.
pixi env llvm11, Release, libstdc++ static: it needs only the system's C libraries. Links through gcc
(LFORTRAN_LINKER): the build ships no clang. OpenMP: add -lgomp after the objects (LFortran links no OpenMP runtime).
Sets FC=lfortran; does not touch CC/CXX, nor unload gcc (lfortran needs it as linker).
]])

local version = "0.69.0-1421-g4c7b34fa2"
local root = pathJoin(os.getenv("HOME"), ".local/opt/lfortran", version)

if not isDir(root) then
  LmodError("LFortran " .. version .. " not found at " .. root)
end

prepend_path("PATH", pathJoin(root, "bin"))

setenv("LFORTRAN_HOME", root)
setenv("LFORTRAN_LINKER", "gcc")
setenv("FC", "lfortran")
