"""Agrega logcat threadtime de uma abertura isolada, sem imprimir mensagens."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import re
import sys

PACKAGE = "zombie.survival.craft.z"
TYPES = """ExternalOfflineServerHost ExternalOfflineServerStep OfflineServerMode
LaunchSettings BuildEmbeddedContent LocalCommandController IServerRecipeAdapter
IServerWorkbenchAdapter IServerBuildingAdapter IServerLocationAdapter""".split()
MARKERS = TYPES + ["Addressables", "AssetBundle", "DeadObjectException",
                   "Firebase Installations Service", "FATAL EXCEPTION", "Fatal signal"]
LINE = re.compile(r"^(\d\d-\d\d \d\d:\d\d:\d\d\.\d+) +(\d+) +\d+ [VDIWEFA] (.*)")


def report(path):
    counts = Counter()
    times = {}
    pid = None
    for line in path.open(errors="replace"):
        match = LINE.match(line)
        if not match:
            continue
        stamp, sender, message = match.groups()
        now = datetime.strptime("2000-" + stamp, "%Y-%m-%d %H:%M:%S.%f")
        start = re.search(r"ActivityManager: Start proc (\d+):" + re.escape(PACKAGE) + "/", message)
        if start:
            if pid:
                raise ValueError("Mais de uma abertura. Separe por execução.")
            pid = start[1]
            origin = now
        if not pid:
            continue
        if "ActivityManager: ANR in " + PACKAGE + " " in message:
            counts["ANR"] += 1
        if sender != pid:
            continue
        counts["linhas"] += 1
        for marker in MARKERS:
            if marker.casefold() in message.casefold():
                counts[marker] += 1
        for label, pattern in (("JNI", r"IL2CPP\s*: JNI_OnLoad"),
                               ("Unity Release", r"Unity\s*: Built from .*Release")):
            if re.match(pattern, message):
                times.setdefault(label, round((now - origin).total_seconds(), 3))
    if not counts["linhas"]:
        raise ValueError("Sem início ou linhas do processo. Verifique os buffers.")
    print("Segundos desde Start proc", times)
    print("Linhas por marcador", {k: counts[k] for k in ["linhas", "ANR", *MARKERS]})


if __name__ == "__main__":
    report(Path(sys.argv[1]))
