import os
import re
import shlex

MAX_CORES = os.cpu_count() or 1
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
PYTHON = re.compile(r"python[\d.]*|py")


def name(word):
    return word.rsplit("/", 1)[-1].lower()


def segments(text):
    for source in (text, COMMENT.sub(r"\1", text)):
        lexer = shlex.shlex(source, posix=True, punctuation_chars=";&|()<>\n")
        lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
        try:
            tokens = list(lexer)
        except ValueError:
            continue
        found, current = [], []
        for token in tokens:
            if set(token) <= SEPARATORS:
                found.append(current)
                current = []
            else:
                current.append(token)
        return [words for words in found + [current] if words]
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


def unwrap(program, words, caps):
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


def limited_run(words, caps):
    if len(words) < 3 or not PYTHON.fullmatch(name(words[0])):
        return None
    scripts = [index for index, word in enumerate(words)
               if word.replace("\\", "/").endswith("limited-run/scripts/run.py")]
    if not scripts or words[scripts[0] + 1:scripts[0] + 2] != ["start"] or "--" not in words[scripts[0]:]:
        return None
    split = words.index("--", scripts[0])
    options = " ".join(words[scripts[0] + 2:split])
    caps["ram"] = caps["ram"] or not re.search(r"--ram-mb[ =]0\b", options)
    return words[split + 1:]
