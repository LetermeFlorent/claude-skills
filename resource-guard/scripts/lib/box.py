import re
import shlex
import socket
from pathlib import Path

from common import TOOL
from heavy import GUARD_CALL, HEREDOC, LIGHT_SCRIPT, PATTERN, is_heavy

BOX = "clm-box"
BOX_ENTRIES = {BOX, "clm-box-enter"}
CONTAINER_MARK = Path("/run/.containerenv")
RUN_PY = Path(__file__).resolve().parents[3] / "limited-run" / "scripts" / "run.py"
MAX_CORES = 2
SHELLS = {"bash", "sh", "zsh", "dash"}
SEPARATORS = set(";&|()\n")
ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*=")
COMMENT = re.compile(r"(^|\s)#[^\n]*", re.MULTILINE)
VALUE_OPTIONS = {
    "nice": {"-n", "--adjustment"}, "ionice": {"-c", "-n", "--class", "--classdata"},
    "timeout": {"-k", "-s", "--kill-after", "--signal"}, "env": {"-u", "-C", "--unset", "--chdir"},
    "stdbuf": {"-i", "-o", "-e"}, "time": {"-f", "-o"}, "exec": {"-a"}, "sudo": {"-u", "-g", "-C", "-D", "-p"},
    "nohup": set(), "command": set(), "setsid": set(), "taskset": set(), "prlimit": set(),
}
POSITIONALS = {"timeout": 1, "taskset": 1}
AS_LIMIT = re.compile(r"^(?:--as=|-v)(\d+)(?::\d+)?$")
RUNTIME_RAM = re.compile(r"--max-old-space-size=\d|-Xmx\d")
BOX_PROGRAM = re.compile(
    r"(?:python[\d.]*|py|pip[\d.]*|node|npm|npx|pnpm|yarn|bun|bunx|deno|ruby|perl|php|lua[\w.]*|rscript|julia|"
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
LIGHT_ONLY = {"--version", "-V", "--help", "-h", "version"}
OLLAMA_SERVER = "serve"


def inside():
    return socket.gethostname() == BOX or CONTAINER_MARK.exists()


def _name(word):
    return word.rsplit("/", 1)[-1].lower()


def _segments(text):
    for source in (text, COMMENT.sub(r"\1", text)):
        lexer = shlex.shlex(source, posix=True, punctuation_chars=";&|()<>\n")
        lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
        try:
            tokens = list(lexer)
        except ValueError:
            continue
        segments, current = [], []
        for token in tokens:
            if set(token) <= SEPARATORS:
                segments.append(current)
                current = []
            else:
                current.append(token)
        return [words for words in segments + [current] if words]
    return None


def _cores(value, as_list):
    try:
        if not as_list:
            return bin(int(value, 16)).count("1")
        total = 0
        for part in value.split(","):
            low, _, high = part.split(":")[0].partition("-")
            total += int(high or low) - int(low) + 1
        return total
    except ValueError:
        return 0


def _unwrap(program, words, caps):
    index, options = 1, []
    while index < len(words) and words[index].startswith("-") and words[index] != "--":
        options.append(words[index])
        index += 2 if words[index] in VALUE_OPTIONS[program] else 1
    index += index < len(words) and words[index] == "--"
    if program == "env":
        while index < len(words) and ASSIGNMENT.match(words[index]):
            caps["env"].update([words[index].split("=", 1)])
            index += 1
    positionals = words[index:index + POSITIONALS.get(program, 0)]
    if program == "taskset":
        if "-p" in options or "--pid" in options or not positionals:
            return None
        caps["cpu"] = 0 < _cores(positionals[0], bool({"-c", "--cpu-list", "-ac"} & set(options))) <= MAX_CORES
    if program == "prlimit":
        caps["ram"] = caps["ram"] or any(AS_LIMIT.match(option) and int(AS_LIMIT.match(option)[1]) > 0
                                         for option in options)
    return words[index + POSITIONALS.get(program, 0):]


def _limited_run(words, caps):
    if len(words) < 3 or not re.fullmatch(r"python[\d.]*|py", _name(words[0])):
        return None
    scripts = [index for index, word in enumerate(words) if word.replace("\\", "/").endswith("limited-run/scripts/run.py")]
    if not scripts or words[scripts[0] + 1:scripts[0] + 2] != ["start"] or "--" not in words[scripts[0]:]:
        return None
    split = words.index("--", scripts[0])
    options = " ".join(words[scripts[0] + 2:split])
    caps["ram"] = caps["ram"] or not re.search(r"--ram-mb[ =]0\b", options)
    return words[split + 1:]


def _pinned(env):
    return any(env.get(pin) not in (None, "", "-1") for pin in GPU_PINS)


def _gpu(program, words, env):
    if program == "ollama":
        return words[1:2] == [OLLAMA_SERVER]
    if GPU_PROGRAM.fullmatch(program) or _pinned(env):
        return True
    return bool(re.fullmatch(r"python[\d.]*|py", program) and GPU_WORDS.search(" ".join(words[1:])))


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
             f"CPU: taskset -c with at most {MAX_CORES} cores."]
    if "GPU" in missing:
        lines.append("  GPU: pin a device and cap VRAM: HIP_VISIBLE_DEVICES=0 GPU_MAX_HEAP_SIZE=<1-99 %> (HIP: torch, "
                     "blender), --device <dev> -ngl <layers> (llama.cpp), HIP_VISIBLE_DEVICES=0 "
                     "OLLAMA_GPU_OVERHEAD=<bytes kept free> (ollama serve).")
    return "\n".join(lines)


def _check(words, caps, box, prefix, kinds):
    caps = {"ram": caps["ram"], "cpu": caps["cpu"], "env": dict(caps["env"])}
    while words:
        program = _name(words[0])
        if ASSIGNMENT.match(words[0]):
            caps["env"].update([words[0].split("=", 1)])
            words = words[1:]
        elif program in BOX_ENTRIES:
            return _check(words[1:], {"ram": False, "cpu": False, "env": {}}, True, f"{BOX} ", kinds)
        elif program in VALUE_OPTIONS:
            rest = _unwrap(program, words, caps)
            if rest is None:
                break
            words = rest
        elif program in SHELLS and len(words) > 2 and re.fullmatch(r"-\w*c\w*", words[1]):
            return _refusal(words[2], caps, box, prefix, kinds)
        elif (rest := _limited_run(words, caps)) is not None:
            words = rest
        else:
            break
    if not words or not box:
        return None
    text, program, env = shlex.join(words), _name(words[0]), caps["env"]
    if GUARD_CALL.search(text) or LIGHT_SCRIPT.match(text) or (len(words) == 2 and words[1] in LIGHT_ONLY):
        return None
    gpu = _gpu(program, words, env)
    if program == "ollama" and not gpu:
        return None
    if not (gpu or PATTERN.match(text) or BOX_PROGRAM.fullmatch(program)):
        return None
    kinds.update(["heavy", "gpu"] if gpu else ["heavy"])
    ram = caps["ram"] or bool(RUNTIME_RAM.search(" ".join([text, *env.values()])))
    missing = [name for name, ok in (("RAM", ram), ("CPU", caps["cpu"]),
                                     ("GPU", not gpu or _gpu_capped(words, env))) if not ok]
    return _message(text, missing, prefix) if missing else None


def _refusal(command, caps, box, prefix, kinds):
    segments = _segments(HEREDOC.sub(" ", command))
    if segments is None:
        return _message(command, ["RAM", "CPU"], prefix) if box and is_heavy(command) else None
    shell = {"ram": caps["ram"], "cpu": caps["cpu"], "env": dict(caps["env"])}
    for words in segments:
        if words[0] == "ulimit":
            shell["ram"] = shell["ram"] or any(
                "v" in word and word.startswith("-") and words[index + 1:index + 2] and words[index + 1].isdigit()
                for index, word in enumerate(words))
        elif words[0] == "export":
            shell["env"].update(word.split("=", 1) for word in words[1:] if ASSIGNMENT.match(word))
        else:
            found = _check(words, shell, box, prefix, kinds)
            if found:
                return found
    return None


def review(command, box=None):
    box = inside() if box is None else box
    kinds = set()
    if not command or (not box and BOX not in command):
        return None, kinds
    return _refusal(command, {"ram": False, "cpu": False, "env": {}}, box, "", kinds), kinds
