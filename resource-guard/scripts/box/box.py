import re
import shlex
import socket
from pathlib import Path

from common import TOOL
from heavy import GUARD_CALL, HEREDOC, LIGHT_SCRIPT, PATTERN, is_heavy
from shellwords import ASSIGNMENT, MAX_CORES, PYTHON, SHELLS, VALUE_OPTIONS, limited_run, name, segments, unwrap

BOX = "clm-box"
BOX_ENTRIES = {BOX, "clm-box-enter"}
CONTAINER_MARK = Path("/run/.containerenv")
RUN_PY = Path(__file__).resolve().parents[3] / "limited-run" / "scripts" / "run.py"
RUNTIME_RAM = re.compile(r"--max-old-space-size=\d|-Xmx\d")
BOX_PROGRAM = re.compile(
    r"(?:pip[\d.]*|npm|npx|pnpm|yarn|bunx|"
    r"gcc[\w.-]*|g\+\+[\w.-]*|cc|c\+\+|clang[\w.+-]*|rustc|javac|java|zig|go|cargo|make|cmake|ninja|meson|"
    r"gem|composer|conda|mamba|pipx|uv|uvx|podman|docker|ffmpeg|blender|whisper[\w.-]*|llama-[\w.-]+|ollama|sd)"
)
GPU_PROGRAM = re.compile(r"blender|whisper[\w.-]*|llama-[\w.-]+|sd")
GPU_WORDS = re.compile(r"torch|tensorflow|jax|vllm|diffusers|transformers|onnxruntime|llama_cpp|rocm|\bhip|cuda|"
                       r"vulkan|whisper|comfy", re.IGNORECASE)
GPU_PINS = {"HIP_VISIBLE_DEVICES", "ROCR_VISIBLE_DEVICES", "CUDA_VISIBLE_DEVICES", "GGML_VK_VISIBLE_DEVICES",
            "LLAMA_ARG_DEVICE"}
GPU_PIN_FLAGS = {"--device", "-dev"}
GPU_LAYER_FLAGS = {"-ngl", "--gpu-layers", "--n-gpu-layers"}
LIGHT_ONLY = {"--version", "-version", "-V", "-v", "--help", "-h", "version"}
LIGHT_VERBS = {"cargo": {"fmt", "metadata", "tree"}, "go": {"fmt", "env", "version", "list"}}
REDIRECT = re.compile(r"\d*[<>]+&?\d*|\d|/dev/null")
OLLAMA_SERVER = "serve"


def inside():
    return socket.gethostname() == BOX or CONTAINER_MARK.exists()


def _pinned(env):
    return any(env.get(pin) not in (None, "", "-1") for pin in GPU_PINS)


def _gpu(program, words, env):
    if program == "ollama":
        return words[1:2] == [OLLAMA_SERVER]
    if GPU_PROGRAM.fullmatch(program) or _pinned(env):
        return True
    return bool(PYTHON.fullmatch(program) and GPU_WORDS.search(" ".join(words[1:])))


def _gpu_capped(words, env):
    pinned = _pinned(env) or bool(GPU_PIN_FLAGS & set(words))
    layers = any(word in GPU_LAYER_FLAGS and words[index + 1:index + 2] and words[index + 1].isdigit()
                 for index, word in enumerate(words)) or env.get("LLAMA_ARG_N_GPU_LAYERS", "").isdigit()
    heap = env.get("GPU_MAX_HEAP_SIZE", "").isdigit() and 0 < int(env["GPU_MAX_HEAP_SIZE"]) < 100
    overhead = env.get("OLLAMA_GPU_OVERHEAD", "").isdigit() and int(env["OLLAMA_GPU_OVERHEAD"]) > 0
    return pinned and (layers or heap or overhead)


def _message(text, missing, prefix):
    lines = [f"{TOOL}: not run: `{prefix}{text}` has no {' / '.join(missing)} cap. Inside {BOX} there are no "
             f"cgroups, so every real job carries its own caps, for example:",
             f"  {prefix}taskset -c 0,1 prlimit --as=2147483648 nice -n 10 {text}",
             f"  {prefix}taskset -c 0,1 python3 -I \"{RUN_PY}\" start -- {text}",
             "  node, npm, vite, java: keep taskset, cap the heap instead of prlimit, which breaks them: "
             "NODE_OPTIONS=--max-old-space-size=1536, or -Xmx1536m.",
             "  RAM: prlimit --as=<bytes>, ulimit -v <KB>, run.py start (not --ram-mb 0) or a heap cap. "
             f"CPU: taskset -c with N cores, N picked from load (limited-run skill), at most {MAX_CORES}.",
             "  Once done, stop it (run.py stop <name>, or kill its PID): a heavy job never outlives its task."]
    if "GPU" in missing:
        lines.append("  GPU: pin a device and cap VRAM: HIP_VISIBLE_DEVICES=0 GPU_MAX_HEAP_SIZE=<1-99 %> (HIP: torch, "
                     "blender), --device <dev> -ngl <layers> (llama.cpp), HIP_VISIBLE_DEVICES=0 "
                     "OLLAMA_GPU_OVERHEAD=<bytes kept free> (ollama serve).")
    return "\n".join(lines)


def _check(words, caps, prefix, kinds):
    caps = {"ram": caps["ram"], "cpu": caps["cpu"], "env": dict(caps["env"])}
    while words:
        program = name(words[0])
        if ASSIGNMENT.match(words[0]):
            caps["env"].update([words[0].split("=", 1)])
            words = words[1:]
        elif program in BOX_ENTRIES:
            return _check(words[1:], {"ram": False, "cpu": False, "env": {}}, f"{BOX} ", kinds)
        elif program in VALUE_OPTIONS:
            rest = unwrap(program, words, caps)
            if rest is None:
                break
            words = rest
        elif program in SHELLS and len(words) > 2 and re.fullmatch(r"-\w*c\w*", words[1]):
            return _refusal(words[2], caps, prefix, kinds)
        elif (rest := limited_run(words, caps)) is not None:
            words = rest
        else:
            break
    if not words or prefix is None:
        return None
    text, program, env = shlex.join(words), name(words[0]), caps["env"]
    rest = [word for word in words[1:] if not REDIRECT.fullmatch(word)]
    light = bool(rest) and (len(rest) == 1 and rest[0] in LIGHT_ONLY or rest[0] in LIGHT_VERBS.get(program, ()))
    if GUARD_CALL.search(text) or LIGHT_SCRIPT.match(text) or light:
        return None
    gpu = _gpu(program, words, env)
    if program == "ollama" and not gpu:
        return None
    if not (gpu or PATTERN.match(text) or BOX_PROGRAM.fullmatch(program)):
        return None
    kinds.update(["heavy", "gpu"] if gpu else ["heavy"])
    ram = caps["ram"] or bool(RUNTIME_RAM.search(" ".join([text, *env.values()])))
    missing = [label for label, ok in (("RAM", ram), ("CPU", caps["cpu"]),
                                      ("GPU", not gpu or _gpu_capped(words, env))) if not ok]
    return _message(text, missing, prefix) if missing else None


def _refusal(command, caps, prefix, kinds):
    found = segments(HEREDOC.sub(" ", command))
    if found is None:
        return _message(command, ["RAM", "CPU"], prefix) if prefix is not None and is_heavy(command) else None
    shell = {"ram": caps["ram"], "cpu": caps["cpu"], "env": dict(caps["env"])}
    for words in found:
        if words[0] == "ulimit":
            shell["ram"] = shell["ram"] or any(
                "v" in word and word.startswith("-") and words[index + 1:index + 2] and words[index + 1].isdigit()
                for index, word in enumerate(words))
        elif words[0] == "export":
            shell["env"].update(word.split("=", 1) for word in words[1:] if ASSIGNMENT.match(word))
        else:
            refused = _check(words, shell, prefix, kinds)
            if refused:
                return refused
    return None


def review(command, box=None):
    box = inside() if box is None else box
    kinds = set()
    if not command or (not box and BOX not in command):
        return None, kinds
    return _refusal(command, {"ram": False, "cpu": False, "env": {}}, "" if box else None, kinds), kinds
