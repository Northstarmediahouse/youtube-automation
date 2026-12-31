"""usage, from the repo root: python3 tools/vidiq_fetch.py <vidIQ job id> channel-1 <NNN>
Saves a finished line-by-line vidIQ voiceover where the voice stage wants it. Run after vidiq_job_poll says
"completed": the links are read from this Claude Code session's own log. Then run the voice stage again."""
import glob, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
job, ch, n = sys.argv[1:]
a = glob.glob(f"{ch}*/videos/{n}-*/audio")[0]; found = {}
for p in glob.glob("/root/.claude/projects/*/*.jsonl"):
    for l in open(p):
        if job in l and "voiceovers/" in l:
            for o in re.findall(r'\{"index":[^{}]*\}', l.replace('\\"', '"')):
                o = json.loads(o); found[o["index"]] = o
L = json.load(open(a + "/vidiq_lines.json"))["lines"]
assert len(found) == len(L) and all(found[i]["charCount"] == len(x["text"]) for i, x in enumerate(L)), "job does not match these lines"
def get(i): subprocess.run(["curl", "-sf", "-m", "60", "-o", f"{a}/{L[i]['file']}", found[i]["audioUrl"]], check=True)
with ThreadPoolExecutor(4) as e: print("saved", len(list(e.map(get, range(len(L))))), "lines")
