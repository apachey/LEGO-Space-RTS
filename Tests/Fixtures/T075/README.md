# Original T075 Crew navigation jam

`original-tick-1425.snapshot` is an unmodified **end-of-tick** snapshot of the
original distributed T075 match, before the shared navigation repair.
SHA-256: `ce6bac6270e9e9d58f6e472feb8b5e763bb8afa1d5d9bca694fad401efcfc2f6`.

Source: `Artifacts/T075-Crew-Repair-2026-10-19/Before/match.replay`, copied from
the preserved `Artifacts/T075-Basic-AI-2026-10-19/match.replay`. The pre-repair
runner reached tick6555 and the original `DA9034DFE7CB9CD5` final hash even with
the new read-only pipeline observer attached. The tape preloads pending commands;
its intermediate hashes therefore differ from live one-tick command buffering.

No worker, resource, obstacle, order, path, cargo or position was edited for this
fixture. Worker7 holds8 Ore returning to receiver18; worker9 has exhausted its
one-cell path outside both exact-goal arrival and mining range; worker10 mines
nearby. The original two regression assertions failed before the repair, with
saved NUnit RED receipts in `Artifacts/T075-Crew-Repair-2026-10-19/Before/`.

The repair tests continue this frozen state with ordinary systems and original
pending commands. Additional focused tests isolate stationary-neighbor safety,
two/three human-ordered workers and topology opening; they do not replace or
relocate the original failing interaction.
