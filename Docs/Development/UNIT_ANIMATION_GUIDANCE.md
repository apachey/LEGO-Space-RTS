# Unit animation guidance — lessons from accepted7302

Use this for future bounded presentation work alongside each unit's approved
Design Spec. The director accepted7302-walk-v6 after actual visual inspection;
[exact authority](../../Content/Presentation/t087-worker-robot-acceptance.json).
The process is reusable; its particular biped cycle is not a roster-wide recipe.

1. **Start with the intended character of motion and visual references.** Inspect
   the source mechanism, mass, support, operator and role. Research comparable
   machines and primary animation evidence before choosing parameters. Explain
   what the player should see: weight, traction, lift, thrust, mechanical effort.
2. **Design believable, expressive motion first.** An idle unit should feel alive;
   movement must read through coherent anticipation, start, travel, turning,
   braking and settling. Give each locomotion class appropriate timing and each
   model a distinct response. Do not substitute a universal sine bob or abrupt
   body translation for a working mechanism.
3. **Move actual geometry.** Bind real parts, preserve attachment/contact and
   installed operators; check every LOD. An empty pivot rotating successfully is
   not animation. Separate physical lamps and their illumination from weapons,
   firing impulses and tool mechanisms; transparency alone never means emission.
4. **Use authorized presentation stylization deliberately.** For7302 only, the
   director explicitly permitted virtual articulation and restrained link-length
   changes where literal LEGO hinge constraints prevented convincing stepping.
   Preserve the accepted rest mesh byte-for-byte and keep all movement, speed,
   collision, damage and command authority in SimCore. This precedent allows a
   proposal for another unit, not blanket permission to override its Design Spec
   or create a new gameplay mechanic.
5. **Treat contact as visible evidence.** Supporting feet should remain planted;
   swinging feet must clear the ground and land coherently. Mechanical skis may
   slide when their approved mechanism calls for it. Wheels, hover and flying
   craft need their own primitives, not the7302 biped gait.
6. **Inspect the actual Godot renderer before claiming success.** Look through
   idle → start → moving → turning → stop at24/44/72 and every relevant LOD.
   Watch attachment, clearance, foot motion, lights and weapon impulses. Check
   from additional angles when the main view hides the mechanism. Compare
   unaffected accepted models against their preserved renderer evidence.
7. **Tests are necessary, not visual approval.** Geometry/hash/contact/state/LOD
   assertions prevent regressions; they cannot certify natural timing or expressive
   movement. A successful animation API call or parameter test proves neither.
8. **Develop the best independent solution before asking for a design choice.**
   Research, prototype, render and improve within authorized scope. Do not keep
   offering the director weak technical workarounds. Isolate a genuinely missing
   authority/evidence decision only after demonstrating the viable alternatives;
   preserve project stop rules rather than inventing approval.

Keep finite reusable motion primitives and unit-specific bindings/parameters.
Record human acceptance with its exact source version and provenance; retain old
PROBLEM comments. Presentation success never closes unrelated geometry, full-roster
content or milestone gates.
