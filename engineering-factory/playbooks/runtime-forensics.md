# Runtime forensics

**You own the diagnosis. Instrument the live process rather than theorizing from source.** The deliverable is a cited diagnosis, not a fix.

Attaching to or patching a production or shared process needs the user's explicit authorization. Prefer a local reproduction.

1. Capture the live signal on the matching surface through a control skill, such as a CPU profile for a spinning process, a heap snapshot for a leak or a browser trace for a visual glitch. Use a real artifact, not a guess.
2. Reduce the artifact to the decisive evidence, such as the function on the hot path, the retainer chain from a leaked object to a GC root, or the loop firing without input. Large artifacts may be parsed by a worker, keeping only the reduced finding in the main thread (`skills/principle-guard-the-context-window/SKILL.md`).
3. Prove the mechanism before believing it. Inject instrumentation into the running process through its debugger, or hotfix the live code without reloading, to confirm the hypothesis cheaply.
4. Map the finding back to source with file, symbol and the line that allocates or schedules.
5. The throughput checkpoint stays one line, `throughput checkpoint: n/a, read-only forensics`.

**Reply.** Give the signal captured, the reduced finding, how you proved the mechanism, the source location and artifact paths. No fix unless asked. Hand back to [Bug fix](bug-fix.md) or [Perf issue](perf-issue.md) once the cause is known.
