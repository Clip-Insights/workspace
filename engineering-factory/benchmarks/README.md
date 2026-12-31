# Benchmarks

`web-app/` replays three real folder bugs from the web app against the `implementer` worker. Use it to compare models or workflows before changing the factory. Assign your own setups to `baseline` and `alternative`. Record the mapping and trial conditions locally. These labels do not launch agents. The suite follows [Open Factory Spec](https://github.com/warpdotdev/open-factory-spec) 0.2.0.

| Path | Holds | Worker may see it |
| --- | --- | --- |
| `web-app/suite.yaml` | Worker, configurations to compare, task order | No |
| `web-app/tasks/<task>.yaml` | Prompt, rubric, full starting commit | Prompt only |
| `web-app/checks/<task>/` | Withheld tests, existing tests to rerun, commit of the real fix | No |

The YAML files use JSON syntax, so `tools/replay` needs only Python 3.9+ and Git. Grading also needs Node 22.24.0 and an installed `web-app`. No command calls a model.

## Run a trial

Keep the historical repository instructions in each export for the baseline. To measure the new process, supply only the selected procedure to the other worker. Keep rubrics and solution commits private.

Run from the factory root, with a full clone of `web-app` beside it. Use `--repo` for another location and `--node` when your default Node differs.

```sh
tools/replay prove                                          # the bugs reproduce and the real fixes pass
tools/replay export rename-shows-saved-name /tmp/trial-1    # writes PROMPT.md and workspace/
```

Give the worker `PROMPT.md` as its input and `workspace/` as its only folder. The workspace is a new Git repository with one commit, no remote and no later history. That does not stop a worker from reading other folders or GitHub, where the fix is public to the team. Run it in a container or account that can reach neither.

```sh
tools/replay grade rename-shows-saved-name /tmp/trial-1/workspace    # shows the patch, runs nothing
tools/replay grade rename-shows-saved-name /tmp/trial-1/workspace \
  --approve DIGEST --config baseline --trial 1 --seconds 410 --cost-usd 0.62
tools/replay compare
```

- **Approval:** a patch runs only under the digest printed after you read it. Any later edit changes the digest.
- **What is graded:** only application code under `src/`. Tests, config and packages come from the starting commit, so a patch cannot weaken its own checks. Other changed files are listed.
- **Sandbox:** on macOS the tests have no network, cannot write outside a temporary folder and can read only Node and the packages in your home directory. Other systems have no built-in sandbox. Use `--no-sandbox` there, inside a disposable machine without credentials.
- **Results:** `--config` appends the outcome to `.replay/results.jsonl`, which Git ignores. `compare` uses the latest grade of each trial and skips grades made with older checks.
- **Exit codes:** 0 passed, 1 failed, 2 could not run, 3 waiting for approval.

The tests judge behavior only. Score the diff against `successCriteria` separately. Run each configuration at least three times per task, because one trial says little.

## Add a task

1. Choose a fixed bug and pin the commit before both the fix and its tests.
2. Describe the symptom in the prompt, including any text or format the withheld tests require. Do not name the fix.
3. Write tests that use the page like a person does, so a different correct fix also passes. List the ones that must fail first under `mustFailBefore`.
4. Check that no [shared lesson](../knowledge/README.md) reveals the bug or its fix, because briefs include them.
5. Add the task to `suite.yaml`, then run `tools/replay prove <task>` and `python3 -m unittest discover -s tests`.
