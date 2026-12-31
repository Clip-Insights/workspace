#!/usr/bin/env python3
"""Print the shared lessons for a repository, task and paths. Never edits the registry or grants approval."""
import argparse
import json
import os
import re
import subprocess
from pathlib import PurePosixPath

import yaml
from jsonschema import Draft202012Validator

from validate import ROOT, UniqueKeys, read, require

FACTORY = "engineering-factory"
PRIVATE = re.compile(r"[\w.+-]+@[\w-]+\.\w+|/(?:Users|home)/|-----BEGIN|\b(?:sk-|gh[pousr]_|AKIA|AIza|eyJ)[\w-]{10,}")


def repositories(config):
    return [FACTORY] + [repo["name"] for repo in config["repositories"]]


def load(config):
    lessons = yaml.load((ROOT / "knowledge/lessons.yaml").read_text(encoding="utf-8"), Loader=UniqueKeys)
    schema = json.loads((ROOT / "knowledge/lessons.schema.json").read_text(encoding="utf-8"))
    errors = [f"{e.json_path}: {e.message}" for e in Draft202012Validator(schema).iter_errors(lessons)]
    require(not errors, "Invalid lessons\n" + "\n".join(errors))
    known, routes = set(repositories(config)), set(config["x-clip"]["routes"])
    owners = re.findall(r"@([\w-]+)", (ROOT.parent / ".github/CODEOWNERS").read_text(encoding="utf-8"))
    solutions = {json.loads(path.read_text(encoding="utf-8"))["fixRef"]
                 for path in ROOT.glob("benchmarks/*/checks/*/check.json")}
    for key, lesson in lessons.items():
        require(lesson["scope"] == ["shared"] or set(lesson["scope"]) <= known,
                f"{key}: scope must be [shared] or names from factory.yaml")
        require(set(lesson["triggers"]["tasks"]) <= routes, f"{key}: unknown task trigger")
        require(lesson["owner"] in owners, f"{key}: owner must be in .github/CODEOWNERS")
        text = json.dumps(lesson)
        require(not PRIVATE.search(text), f"{key}: remove the email address, home path or credential")
        for source in lesson["evidence"]:
            require(source["repo"] in known, f"{key}: unknown evidence repository")
            require(source["commit"] not in solutions and not source["path"].startswith("benchmarks/"),
                    f"{key}: evidence would reveal a benchmark answer")
    return lessons


def git(repo, *args):
    # A Git hook exports GIT_DIR and similar, which would redirect the command to another repository.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    return subprocess.run(["git", "-C", str(repo), *args], env=env, capture_output=True)


def check_evidence(lessons):
    """Check each citation against the checkouts that are present. Return how many could not be checked."""
    unchecked = 0
    for key, lesson in lessons.items():
        for source in lesson["evidence"]:
            repo = ROOT.parent if source["repo"] == FACTORY else ROOT.parent / source["repo"]
            merged = git(repo, "merge-base", "--is-ancestor", source["commit"], "origin/main").returncode if (repo / ".git").exists() else None
            if merged not in (0, 1):
                if (repo / ".git").exists() and git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() == b"false":
                    require(git(repo, "cat-file", "-e", source["commit"] + "^{commit}").returncode == 0,
                            f"{key}: unknown evidence commit in {source['repo']}")
                unchecked += 1
                continue
            place = f"{source['repo']}@{source['commit'][:9]}"
            require(merged == 0, f"{key}: {place} is not on origin/main. Fetch it, or cite a merged commit")
            require(git(repo, "cat-file", "-e", f"{source['commit']}:{source['path']}").returncode == 0,
                    f"{key}: {source['path']} does not exist at {place}")
    return unchecked


def locate(path, known):
    """Split a path into the repository it names, if any, and the parts inside that repository."""
    value = PurePosixPath(path)
    require(not value.is_absolute() and ".." not in value.parts,
            f"Give {path} relative to its repository, or start it with the repository name")
    named = value.parts[0] if value.parts and value.parts[0] in known else None
    return named, value.parts[1:] if named else value.parts


def select(lessons, repos, task=None, targets=(), state="active"):
    """Return the matching lesson ids, then the ids in scope that the task or paths ruled out."""
    shown, filtered = [], []
    for key, lesson in lessons.items():
        scope, tasks, places = lesson["scope"], lesson["triggers"]["tasks"], lesson["triggers"]["paths"]
        if lesson["lifecycle"]["state"] != state or not {"shared", *repos} & set(scope):
            continue
        # A file inside a trigger and a folder that contains one both match.
        near = any(all(a == b for a, b in zip(parts, PurePosixPath(place).parts))
                   for repo, parts in targets if repo is None or scope == ["shared"] or repo in scope
                   for place in places)
        fits = (not task or not tasks or task in tasks) and (not targets or not places or near)
        (shown if fits else filtered).append(key)
    return shown, filtered


def report(config, repos, task=None, paths=(), state="active"):
    known = repositories(config)
    targets = [locate(path, known) for path in paths]
    named = [repo for repo in known if repo in {target[0] for target in targets}]
    require(not repos or set(named) <= set(repos), "A path names a repository that was not selected")
    repos = repos or named or (known if state == "proposed" else [])
    lessons = load(config)
    shown, filtered = select(lessons, repos, task, targets, state)
    lines = [f"## {'Unreviewed proposals' if state == 'proposed' else 'Shared lessons'} · "
             + " · ".join([", ".join(repos) or "shared only", task or "any task", ", ".join(paths) or "any path"]), ""]
    lines += ["Do not act on these. An owner must review them first." if state == "proposed" else
              "Lessons are evidence, not permission. Repository rules and the current code take precedence.", ""]
    for key in shown:
        lesson = lessons[key]
        triggers = lesson["triggers"]
        lines += [f"### {key}", "", f"- Applies to: {', '.join(lesson['scope'])}"
                  + "".join(f" · {', '.join(triggers[kind])}" for kind in ("tasks", "paths") if triggers[kind])]
        lines += [f"- {name.replace('_', ' ').capitalize()}: {lesson[name].strip()}"
                  for name in ("symptom", "failed_approach", "remedy", "verification")]
        lines += [f"- Evidence: {s['repo']}@{s['commit'][:9]} {s['path']}" for s in lesson["evidence"]]
        lines += [f"- Owner: {lesson['owner']}", ""]
    if not shown:
        lines += ["No matching lesson.", ""]
    if filtered:
        lines += [f"In scope but ruled out by the task or paths: {', '.join(filtered)}", ""]
    if not repos:
        lines += [f"Name a repository to see its lessons: {', '.join(known)}", ""]
    return "\n".join(lines)


def main():
    config = read(ROOT / "factory.yaml", "factory")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", nargs="*", help="Defaults to those named by --path, otherwise shared lessons only.")
    parser.add_argument("--task", choices=config["x-clip"]["routes"], help="The playbook in use.")
    parser.add_argument("--path", action="append", default=[], help="A file or folder in the repository. Repeat as needed.")
    parser.add_argument("--proposed", action="store_true", help="List proposals that await an owner's review instead.")
    parser.add_argument("--check", action="store_true", help="Validate the registry and its evidence.")
    args = parser.parse_args()
    unknown = set(args.repository) - set(repositories(config))
    if unknown:
        parser.error(f"unknown repository {', '.join(sorted(unknown))}")
    try:
        if args.check:
            lessons = load(config)
            unchecked = check_evidence(lessons)
            print(f"{len(lessons)} lessons passed. {unchecked} citations could not be checked in this checkout")
        else:
            print(report(config, args.repository, args.task, args.path, "proposed" if args.proposed else "active"))
    except ValueError as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
