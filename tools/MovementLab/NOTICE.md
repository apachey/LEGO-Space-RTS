# Isolated movement feasibility experiment

This directory is research tooling, never referenced by production projects.

The cutoff-circle and velocity-obstacle cone geometry in
`Experimental/LabVelocityConstraints.cs` is informed by/adapted to fixed point
from RVO2 `src/Agent.cc`, commit `6b4eb00a93a9f3abf723235ff006d6aad3e2f212`.
Copyright 2008 University of North Carolina at Chapel Hill and its contributors:
Jur van den Berg, Stephen J. Guy, Jamie Snape, Ming C. Lin, Dinesh Manocha.
RVO2 is Apache-2.0; see the included `LICENSE-RVO2-Apache-2.0.txt`.
https://github.com/snape/RVO2

Changes include Q16.16 arithmetic, deterministic tie/order handling, asymmetric
responsibility for Heavy/stationary agents, existing acceleration/kinematic and
terrain/corridor constraints, and independent bounded feasible-set enumeration
instead of RVO2's floating-point linear programs. This is NOT an RVO2 build and
does not inherit its guarantees. Infeasible sets and safety cancellations are
reported. No GPL implementation or external runtime dependency is included.

Recast/DetourCrowd obstacle-sampling source was studied as a comparison
(zlib, Mikko Mononen); no Detour source or native authority was linked.

Replays/snapshots use the original formats. The experimental mode and source
hashes are explicit external run configuration. Production code cannot replay
an experimental tape with the experimental algorithm without the isolated
assembly/configuration; a hash match is asserted only in its recorded mode.
