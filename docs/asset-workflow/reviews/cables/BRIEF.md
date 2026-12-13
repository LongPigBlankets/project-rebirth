# Cable visuals

Owner request: one black overhead cable appearance, multiple wires connecting the approved G1–G4 pylons; underground cables shown as thin straight light threads, similar to the existing pipe overlay. Underground cables must not carry 100kV or higher.

Build procedural runtime meshes because span length and endpoint elevation vary. No image-generation calls or new cable grade ladder. Overhead material remains identical across grades. Use each pylon's explicit phase/subconductor and shield-wire anchors, never ground-level goods ports. Keep parallel bundles separated, include simple bundle spacers, and preserve phase identity. Overhead sag is a parabolic visual approximation, not a tension solver. These are straight-line support scenarios; corners, terminal equipment and grade transitions need their own supports later.

Underground legs remain straight with sharp route vertices. Pale grey body and a soft halo; no pipe bore, flanges, elbow fittings or contents bands. Preserve actual route depth. Hide these geometry nodes by default and reveal them in the underground view. Reject non-finite, unknown, zero and negative nominal voltage as well as values at or above 100kV. This is the requested game rule; it is not a claim about real underground transmission capability.

Review G1–G4 connected pairs, bundle/anchor alignment, near/medium/far cost, unequal endpoint heights and underground routing. Reuse the existing pipe halo shader. The runtime helper and validation are reusable game code; player placement, underground terrain visibility, save/load routing, terrain clearance and electrical transfer simulation are not yet integrated.
