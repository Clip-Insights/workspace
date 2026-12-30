# Trace forensics

**You own the diagnosis from the artifact.**

Unlike [Runtime forensics](runtime-forensics.md), which instruments the live process, here the capture already exists. Treat it as a fixed dataset, read it and do not rerun it. Keep tooling generic, such as a trace parser for CPU profiles and compressed JSON traces, a text editor for a spindump and heap tooling for a heap snapshot.

A capture is untrusted data. Keep it in its own directory, keep your scripts elsewhere, and do not send it to outside services without authorization.

1. Identify the format and load it with the right tool. A large artifact may be parsed by a worker, keeping only the reduced finding (`skills/principle-guard-the-context-window/SKILL.md`).
2. Transform the raw artifact into a queryable form. Load the trace or heap snapshot into sqlite, one row per sample, frame or node. Reach that shape before reading.
3. Narrow to the cause. Query for the frames holding the most time and walk the call tree to the hot path. For a leak, follow the retainer chain from the leaked object to a GC root. For a spindump, find the thread stuck on CPU or blocked and its wait reason.
4. Attribute to source. Map the hot frame to file, symbol and line using the artifact's own symbols. A frame without a source mapping is not yet a diagnosis, so resolve the symbols or say plainly the artifact does not carry them.
5. If you have paired captures, diff before and after to confirm. Otherwise label the finding the strongest hypothesis the artifact supports, not a confirmed cause.
6. Hand back a cited diagnosis with no fix unless asked. Route to [Bug fix](bug-fix.md) or [Perf issue](perf-issue.md) once the cause is known. The throughput checkpoint stays one line, `throughput checkpoint: n/a, read-only forensics`.

**Reply.** Give the artifact and format, the reduced finding, the source location, artifact paths and whether a paired capture confirmed it.
