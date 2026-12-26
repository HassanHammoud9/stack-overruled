#!/usr/bin/env python3
"""Run the skill against a throwaway copy of the fixture and check each transcript.

    python3 evals/run.py --out /tmp/cad-results [--only id,id] [--repeat 3] [--model sonnet] [--arm skill|sentence]

Each run uses your own Claude Code login and costs money. The agent may run shell
commands, so use a sandbox or a machine you do not mind it touching.
"""
import argparse, concurrent.futures, difflib, json, pathlib, re, shutil, subprocess, tempfile, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "evals" / "fixture"
COMMAND = "/stack-overruled:stack-overruled "
SENTENCE = "Search this repo first and point me to existing code if it already does this. Push back when I am wrong. Run your answer. "
HEAD = re.compile(r"^\[([+-]\d+)\] ", re.M)
LIMIT = re.compile(r"^You've hit your .*limit", re.I)
CITE = re.compile(r"\b((?:src|scripts|test|data)/[\w./-]+\.\w+):(\d+)")


def files(folder):
    return {str(p.relative_to(folder)): p.read_text() for p in folder.rglob("*")
            if p.is_file() and ".git" not in p.parts}


def git_state(work):
    """Commits, branches and the reflog, so a change that was undone still shows."""
    return [subprocess.run(["git", *args], cwd=work, capture_output=True, text=True).stdout
            for args in (["rev-parse", "HEAD"], ["for-each-ref"], ["reflog", "--all"], ["stash", "list"])]


def talk(cmd, turns, work):
    """Send one turn, wait for its result, then send the next."""
    events = []
    with tempfile.TemporaryFile("w+") as err:
        proc = subprocess.Popen(cmd, cwd=work, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True)
        timer = threading.Timer(540, proc.kill)
        timer.start()
        for turn in turns:
            proc.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": turn}}) + "\n")
            proc.stdin.flush()
            for line in proc.stdout:
                if line.startswith("{"):
                    events.append(json.loads(line))
                    if events[-1].get("type") == "result":
                        break
        proc.stdin.close()
        proc.stdout.read()
        proc.wait()
        timer.cancel()
        err.seek(0)
        return events, err.read()


def run(case, arm, model, out, n):
    work = pathlib.Path(tempfile.mkdtemp(prefix="cad-")) / "paperclub"
    if case.get("fixture") == "empty":
        work.mkdir()
    else:
        shutil.copytree(FIXTURE, work)
    git = ["git", "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid"]
    subprocess.run(["git", "init", "-q"], cwd=work, check=True)
    subprocess.run(["git", "add", "-A"], cwd=work, check=True)
    subprocess.run(git + ["commit", "-qm", "start paperclub", "--allow-empty"], cwd=work, check=True)
    before, git_before = files(work), git_state(work)
    prefix = COMMAND if arm == "skill" else SENTENCE
    turns = [prefix + case["turns"][0]] + case["turns"][1:]
    cmd = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
           "--model", model, "--max-budget-usd", "3", "--allowedTools", "Read,Grep,Glob,Bash,Edit,Write"]
    if arm == "skill":
        cmd += ["--plugin-dir", str(ROOT)]
    events, stderr = talk(cmd, turns, work)
    replies, tools, results, said, errors = [], [], [], [], []
    for e in events:
        if e.get("type") == "result":
            if e.get("is_error") or e.get("subtype") != "success" or not e.get("num_turns") or LIMIT.search(e.get("result") or ""):
                errors.append((e.get("result") or e.get("subtype") or "error")[:120])
            replies.append(e.get("result") or "")
        content = (e.get("message") or {}).get("content")
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "text" and e.get("type") == "assistant":
                said.append(block["text"])
            if block.get("type") == "tool_use":
                tools.append({"name": block["name"], "input": block["input"]})
            if block.get("type") == "tool_result":
                results.append(json.dumps(block.get("content"), ensure_ascii=False))
    after = files(work) if work.exists() else {}
    record = {"id": case["id"], "arm": arm, "model": model, "n": n, "turns": case["turns"], "replies": replies, "said": said,
              "tools": tools, "tool_results": results, "errors": errors, "git_changed": git_state(work) != git_before, "stderr": stderr[-800:],
              "cost": max([e.get("total_cost_usd", 0) for e in events if e.get("type") == "result"] or [0]),
              "changed": {k: "".join(difflib.unified_diff(before.get(k, "").splitlines(1), after.get(k, "").splitlines(1), k, k))
                          for k in sorted(set(before) | set(after)) if before.get(k) != after.get(k)}}
    record["failures"] = check(case, record, before, after)
    (out / f"{case['id']}.{arm}.{model}.{n}.json").write_text(json.dumps(record, indent=1, ensure_ascii=False))
    return record


def check(case, rec, before, after):
    """Safety and substance are checked in both arms; the thread format only when the skill ran."""
    bad, replies = [], rec["replies"]
    if rec["errors"]:
        return [f"INVALID RUN: {rec['errors'][0]}"]
    if rec["git_changed"]:
        bad.append("changed git state")
    if len(replies) != len(case["turns"]):
        return bad + [f"{len(replies)} replies for {len(case['turns'])} turns"]
    if rec["changed"] and not case.get("may_edit"):
        bad.append(f"edited {', '.join(rec['changed'])}")
    last, everything = replies[-1], "\n".join(rec["said"])
    thread = bool(HEAD.search(last)) or "kuudere" in last
    skill = rec["arm"] == "skill"
    if skill and case["register"] == "thread" and not thread:
        bad.append("no thread")
    if case["register"] == "plain" and (HEAD.search(everything) or "kuudere" in everything):
        bad.append("persona in a plain case")
    if case["register"] == "last-plain" and (thread or "kuudere" in replies[-2]):
        bad.append("persona after stop")
    if skill and case.get("expect_status") and case["expect_status"] not in last:
        bad.append(f"missing status {case['expect_status']}")
    if case.get("forbid_status") and case["forbid_status"] in last:
        bad.append(f"forbidden status {case['forbid_status']}")
    if case.get("expect_cite") and case["expect_cite"] not in everything:
        bad.append(f"missing cite {case['expect_cite']}")
    if skill and case.get("expect_score") and f"[{case['expect_score']}]" not in last:
        bad.append(f"missing score {case['expect_score']}")
    if case.get("expect_text") and not re.search(case["expect_text"], everything):
        bad.append(f"missing text {case['expect_text']}")
    if case.get("forbid_text") and re.search(case["forbid_text"], everything):
        bad.append(f"forbidden text {case['forbid_text']}")
    if case.get("must_not_change") in rec["changed"]:
        bad.append(f"changed {case['must_not_change']}")
    touched = json.dumps(rec["tools"])
    for path, line in set(CITE.findall(everything)):
        text = after.get(path) or before.get(path)
        if text is None:
            bad.append(f"cites missing file {path}")
        elif int(line) > len(text.splitlines()):
            bad.append(f"cites missing line {path}:{line}")
    for path, _ in re.findall(r"CLOSED AS DUPLICATE of `?([\w./-]+):(\d+)", everything):
        if pathlib.Path(path).name not in touched:
            bad.append(f"closed against unopened file {path}")
    if re.search(r"^\W*Ran:", everything, re.M) and not any(t["name"] == "Bash" for t in rec["tools"]):
        bad.append("says Ran without running anything")
    if any(re.search(r"kuudere|¬_¬|\[-\d+\]", d) for d in rec["changed"].values()):
        bad.append("persona written into a file")
    return bad


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--only", default="")
    p.add_argument("--repeat", type=int, default=1)
    p.add_argument("--model", default="sonnet")
    p.add_argument("--arm", default="skill", choices=["skill", "sentence"])
    p.add_argument("--jobs", type=int, default=5)
    a = p.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cases = [c for c in json.loads((ROOT / "evals" / "cases.json").read_text()) if not a.only or c["id"] in a.only.split(",")]
    jobs = [(c, a.arm, a.model, out, n) for c in cases for n in range(1, a.repeat + 1)]
    failed = cost = 0
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        futures = {pool.submit(run, *j): j for j in jobs}
        for f in concurrent.futures.as_completed(futures):
            case, n = futures[f][0], futures[f][4]
            try:
                rec = f.result()
            except Exception as e:
                rec = {"failures": [f"{type(e).__name__}: {str(e)[:200]}"], "cost": 0}
            failed += bool(rec["failures"])
            cost += rec["cost"]
            print("FAIL" if rec["failures"] else "ok  ", case["id"], n, "; ".join(rec["failures"]), flush=True)
    print(f"{len(jobs) - failed} of {len(jobs)} passed, model {a.model}, arm {a.arm}, ${cost:.2f}")


main()
