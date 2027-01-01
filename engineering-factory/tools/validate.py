import json
import re
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "vendor/open-factory"
REGISTRY = Registry().with_resources(
    (p.name, Resource.from_contents(json.loads(p.read_text(encoding="utf-8"))))
    for p in SCHEMAS.glob("*.schema.json")
)


class UniqueKeys(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise ValueError(f"Duplicate mapping key near line {node.start_mark.line + 1}")
        return result


def read(path, kind):
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        if not text.startswith("---\n"):
            raise ValueError(f"Missing frontmatter in {path}")
        text, _, body = text[4:].partition("\n---\n")
        if not body.strip():
            raise ValueError(f"Missing body in {path}")
    data = yaml.load(text, Loader=UniqueKeys)
    if kind == "skill":
        if data["name"] != path.parent.name or not data["description"].strip():
            raise ValueError(f"Invalid skill identity in {path}")
    else:
        schema = REGISTRY.contents(f"{kind}.schema.json")
        Draft202012Validator(schema, registry=REGISTRY).validate(data)
    return data


def require(value, error):
    if not value:
        raise ValueError(error)


def validate_graph(graph, workers):
    lead = [name for name, role in workers.items() if role == "foreman"]
    require(lead == [graph["worker"]], "Need exactly one matching foreman")
    stages = graph["stages"]
    edges = {}
    for key, stage in stages.items():
        require(stage["worker"] in workers, f"Unknown worker at {key}")
        require(isinstance(stage["prompt"], str), f"Expected inline stage prompt at {key}")
        dest = stage["to"]
        edges[key] = {dest} if isinstance(dest, str) else {t["stage"] for t in dest}
        require(edges[key] <= set(stages) | {"end"}, f"Unknown destination at {key}")
    first = graph["start"]["to"]
    require(first in stages, "Invalid entry")
    seen = {first}
    done = {"end"}
    for _ in stages:
        for key, targets in edges.items():
            if key in seen:
                seen.update(targets)
            if targets & done:
                done.add(key)
    require(set(stages) <= done & seen, "A stage is unreachable or cannot reach end")


def validate_delivery(graph):
    """Delivery runs by default, so only checked work may reach it and only the foreman may act."""
    stages = graph["stages"]
    deliver = stages["deliver"]
    require(deliver["worker"] == graph["worker"], "Only the foreman may deliver")
    require("authorization" in deliver.get("gates", {}), "Delivery needs an authorization gate")
    sources = {key for key, stage in stages.items() if not isinstance(stage["to"], str)
               and any(edge["stage"] == "deliver" for edge in stage["to"])}
    sources |= {key for key, stage in stages.items() if stage["to"] == "deliver"}
    require(sources == {"verify", "audit"}, "Only verify and audit may lead to delivery")


def headings(text):
    """GitHub's anchors for the headings of a document."""
    return {re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
            for title in re.findall(r"^#+ (.+?)\s*$", text, re.MULTILINE)}


def check_links(path):
    text = path.read_text(encoding="utf-8")
    for target, anchor in re.findall(r"\]\(([^\s)#]*)(?:#([^\s)]+))?", text):
        if target.startswith(("https:", "http:")):
            continue
        linked = path.parent / target if target else path
        require(linked.exists(), f"Broken link {target} in {path}")
        if anchor:
            require(anchor in headings(linked.read_text(encoding="utf-8")), f"Broken anchor {target}#{anchor} in {path}")
    for target in re.findall(r"`((?:skills|workers|playbooks)/[\w/-]+\.md)`", text):
        require((ROOT / target).is_file(), f"Missing dependency {target} in {path}")


def catalog():
    factory = read(ROOT / "factory.yaml", "factory")
    workers = {}
    for path in ROOT.glob("workers/*/worker.md"):
        worker = read(path, "worker")
        require("spawnableBy" not in worker, "Blueprint owns worker routing")
        workers[path.parent.name] = worker.get("workerRole")
    graph = factory["blueprint"]
    validate_graph(graph, workers)
    validate_delivery(graph)
    routes = factory["x-clip"]["routes"]
    require(set(routes) == {p.stem for p in ROOT.glob("playbooks/*.md")}, "Playbook routing drift")
    require({p.name[:-6] for p in ROOT.glob("policies/*.md.in")} ==
            {r["name"] for r in factory["repositories"]}, "Repository policy drift")
    names = set()
    for path in ROOT.glob("scorers/*/scorer.md"):
        data = read(path, "scorer")
        labels = data["labels"]
        require(len({l["value"] for l in labels}) == len(labels), f"Duplicate labels in {path}")
        require({l["score"] >= data["passingScore"] for l in labels} == {True, False},
                f"Missing pass/fail in {path}")
        require(data["name"] not in names, "Duplicate scorer")
        names.add(data["name"])
    require({"Correctness", "Maintainability", "Efficiency"} <= names, "Missing project scorer")
    suites = set()
    for path in ROOT.glob("benchmarks/*/suite.yaml"):
        data = read(path, "benchmark-suite")
        require(data.get("worker") in workers, f"Invalid benchmark worker in {path}")
        require(data["name"] not in suites, f"Duplicate suite name in {path}")
        suites.add(data["name"])
        variants = data.get("configurations", [])
        require(len({v["name"] for v in variants}) == len(variants), f"Duplicate configuration in {path}")
        for variant in variants:
            for override in variant.get("workers", []):
                require(override["worker"] in workers, f"Unknown variant worker in {path}")
        tasks = {p.stem for p in (path.parent / "tasks").glob("*.yaml")}
        require(tasks and tasks == set(data["tasks"]), f"Task list drift in {path}")
        for name in tasks:
            task = read(path.parent / "tasks" / (name + ".yaml"), "benchmark-task")
            require(task.get("startingRepoRefs"), f"Unpinned task {name}")
    skills = {}
    for path in sorted(ROOT.glob("skills/*/SKILL.md")):
        skills[path.parent.name] = read(path, "skill")["description"]
    lines = ["# Engineering procedures", "", "Choose a playbook by goal. Open specialist skills only as needed.", "", "## Playbooks", ""]
    for name, goal in routes.items():
        lines.append(f"- [{name}](playbooks/{name}.md) · {goal}")
    lines += ["", "## Skills", ""]
    for name, goal in skills.items():
        lines.append(f"- [{name}](skills/{name}/SKILL.md) · {goal}")
    sources = [path for path in ROOT.glob("*.md") if path.name != "CATALOG.md"]
    for folder in ("playbooks", "skills", "workers", "scorers", "benchmarks", "policies", "knowledge"):
        sources.extend((ROOT / folder).rglob("*.md"))
    for path in sources:
        check_links(path)
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", action="store_true")
    args = parser.parse_args()
    result = catalog()
    path = ROOT / "CATALOG.md"
    if args.catalog:
        path.write_text(result, encoding="utf-8")
    require(path.exists() and path.read_text(encoding="utf-8") == result, "Run uv run tools/validate.py --catalog")
    print("Schemas, worker graph, routing, policies and catalog passed")
