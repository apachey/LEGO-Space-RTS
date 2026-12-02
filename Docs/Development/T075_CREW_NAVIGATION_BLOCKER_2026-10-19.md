# T075 — Crew delivery navigation blocker —2026-10-19

**Current addendum — director-authorized repair implemented.** The director
subsequently authorized investigation and a bounded root-cause fix in the existing
movement architecture. The unchanged original1425 snapshot now delivers Worker7's
8 Ore at1442 and resumes mining; new actual-match hash`444E2F86CAAAA590`.
[Current repair, traces and verification](T075_CREW_NAVIGATION_REPAIR_2026-10-19.md).
The original blocker/stop report below is preserved as the **pre-authorization
historical checkpoint**, including its two unsuccessful resource/assignment variants.

**BLOCKING_NOW T075 / ARCHITECTURE REVIEW REQUIRED.** The legal AI match wins,
but sustained worker navigation stalls violate the requested no-idle-deadlock
quality gate. No third implementation attempt, traffic coordinator, scheduler,
new planner/solver or movement-architecture change is authorized.

## Reproduction and player impact

Run `bash 'Builds/macOS/Play T075 AI Match.command' --smoke` or
`DOTNET_ROLL_FORWARD=Major dotnet HeadlessSim/bin/Debug/net8.0/HeadlessSim.dll --t075-match Artifacts/T075-Basic-AI-2026-10-19`.
Both run the ordinary authoritative command path, complete the attack and exit1
because the navigation gate remains blocked. Interactive launch still opens the
same match; the AI status explicitly identifies simulation path delay.

At tick6555 the prepared opposing HQ has actually been destroyed. All33 bot
commands passed existing server validation; ordinary replay produces the same
`DA9034DFE7CB9CD5` state hash as Godot. Worker7 is returning cargo to the HQ west
edge near(100.25,74.61). Worker9 is nearby on an ordinary resource approach; only worker7 meets the final
persistent-stall gate. Worker7 has HasTarget=true, full8/8 cargo, zero velocity
and5136 stalled ticks (256.8s).
This is sustained movement failure, not deliberate AI waiting, unaffordability,
production timing, hidden target knowledge, or a fabricated combat result.

Affected workers lose productive time and throughput. The bot still mines,
delivers Ore, completes a paid Service Bay and three paid Loader Dozer and wins
at5m27.75s. Match completion does not waive the failed economy/navigation gate.
Exact current evidence: `Artifacts/T075-Basic-AI-2026-10-19/match-result.json`,
`match.replay`, `distributed-final-state.txt`, `distributed-replay.log`,
`Godot/result.txt`, `godot-smoke.log`, `final-nunit.log` and the real Metal captures.

## Two materially different bounded implementations

1. **Original nearest-visible-deposit opening.** Two authored deposits per side,
   bot positions(106,87)/(106,94); initially only the first was visible. Six legal
   Crew, ordinary harvesting/receiving, five initial harvest assignments and one
   builder. The complete match finished at6555 with hash`CFBE25FB0FE83CF2`.
   Workers7,8,9,11 showed thousands of stalled ticks on the delivery/resource
   approaches. Preserved `final-state.txt` and `replay-final.log` describe this
   original fixture. No free funding, AI micro-teleport or movement replacement.
2. **Distributed two-deposit opening.** Authored deposits moved to(98,73) and
   (106,91), mirrored for the human side; one starting Crew was positioned to see
   the northern deposit. A stateless least-assigned-deposit choice, with distance
   and stable ID ties, distributes the six workers3/3. Same500/120/0 resources,
   capacities, costs, native gathering and simulation. Income improves, but the
   west-side harvest/delivery interaction still strands worker7. Final
   hash`DA9034DFE7CB9CD5`; actual match sequence and replay succeed, navigation fails.

Neither implementation modifies SimCore movement, footprints, clearance,
reservations, local separation, gathering rates or receiving rules. The second
is the current reviewable prototype. Both expose the problem; neither is claimed
as a root-cause navigation repair. The failing regression is retained in
`T075BasicAiTests.CompleteMatchReplaysAllCommandsAndMatchesEveryLiveBoundaryHash`,
after legal-command and every live-boundary replay-hash assertion.

## Decision required

Recommend a separately approved bounded investigation of existing Harvest/
StartDelivery approach points and LocalSeparation interaction in this small
worker/HQ fixture, with a minimal regression and a fix within the approved
movement architecture if supported by evidence. Trace evidence suggests mutual
blocking near approach/receiving points; the exact movement cause is not yet
proven. No custom traffic layer or solver is proposed as an implicit next step.

The older Stress60 large-battle gate remains BLOCKING_LATER for M9; it is not
silently promoted. This small, directly playable worker failure is independently
BLOCKING_NOW for the requested T075 deliverable. Director scope approval is
required before another implementation attempt.
