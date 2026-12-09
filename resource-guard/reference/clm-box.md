# Inside the clm-box container

Hook knows it runs in box when hostname is `clm-box` or `/run/.containerenv` exists. Box has no cgroups, so
caps come from each command. Real work there (build, test, compiler, package manager, server, container, GPU
program, interpreter running a test, server or heavy module) is blocked with exit 2 unless every program carries
caps below. Plain interpreter call (`python3 x.py`, `python3 -c`, `node a.js`) passes. Heavy job, once done, is
stopped (`run.py stop <name>` or kill its PID), never left running.

| Cap | Accepted |
|---|---|
| RAM | `prlimit --as=<bytes>`, `ulimit -v <KB>` earlier in same command, `run.py start` without `--ram-mb 0`, or heap cap `--max-old-space-size=<MB>` (also in `NODE_OPTIONS`) or `-Xmx` |
| CPU | `taskset -c <list>` or mask, N cores picked from load as limited-run's rule 1 says |
| GPU | device pin (`HIP_VISIBLE_DEVICES`, `ROCR_VISIBLE_DEVICES`, `GGML_VK_VISIBLE_DEVICES`, `LLAMA_ARG_DEVICE`, `--device`) plus VRAM cap: `GPU_MAX_HEAP_SIZE=<1-99>` (HIP heap, % of board memory), `-ngl <layers>` or `LLAMA_ARG_N_GPU_LAYERS` (llama.cpp), `OLLAMA_GPU_OVERHEAD=<bytes>` (VRAM ollama keeps free) |

Example: `taskset -c 0,1 prlimit --as=2147483648 nice -n 10 make -j2`. GPU program = `ollama serve`, `llama-*`,
`whisper*`, `blender`, `sd`, Python naming torch, tensorflow, jax, vllm, rocm, hip, cuda, vulkan and alike, or
any command with a device pin set. Read-only commands, `--version` and `--help` pass. On host, only what goes
through `clm-box` or `clm-box-enter` is checked; caps placed before `clm-box` do not cross into box. Allowed
command runs at once: box commands never wait for room. Detection reads command line only: script run as
`bash x.sh` or Python script loading torch without naming it is not seen.
