# Plantasia: design read

Sources: the favourite concept art (`2-concept/leo-gpt-image-2.6-sunburst-20261125-184057.jpg`: the wand upright on the right, the sensor in the bottom-left panel and in the pot) and the favourite control drawing (`3-layout/BEST_tekGemini_Generated_Image_px5t1lpx5t1lpx5t.jpeg`: wand front, side, back, top and 3/4 views; sensor front, side, top and 3/4 views). The hosts' first control drawing (`hero_Gemini…2c7r6o2c7r6o2c7r.jpeg`) drew a second USB-C in the base's end; the new favourite removes it.

**What to trust.** The concept sets the look: a walnut-brown carved wand wound with gold vines, a gold ferrule at the base, a small gold cup holding a glowing crystal orb, a black-framed bar screen glowing green, a round gold button with a leaf sprout, and a plain pewter-grey sensor with a leaf emblem and two pale prongs. The control drawing gives the outlines, proportions and where the outside features sit (it adds the mic pinhole above the screen and the speaker grille on the back, which the hosts asked for). Its text on the screen, the labels and the swirl texture are AI ornament. Sizes come from the brief ("about 16 inches and no longer") and the parts.

**Where the two images disagree (the concept wins):**
- **USB-C position.** The concept puts the USB-C on the front of the gold base band, under the screen and button; the control drawing's back view puts it on the back. **Back**, by the hosts' decision (chat, 2026-11-25: "place the usb port on the back side of the wand as shown in the latest control drawing"). The front then carries only the screen, the button and the mic pinhole, and the cable trails away from the hand.
- **Shaft thickness.** The control drawing's shaft is about 25 % fatter near the orb (0.042 of the length vs the concept's 0.022). The concept's slender tip, with the taper concentrated in the top third, is the wizard's-wand look, so its profile is the one traced below.

Orientation in the model: Z up the wand's axis, base on z 0, orb on top. **Front (screen, button, mic) faces −Y**; the back (+Y) carries the speaker grille and, low on the ferrule, the USB-C. The sensor stands beside the wand at x +75, prongs down (tips on z 0), leaf emblem facing −Y.

---

## Wand

### Signature features

| # | Feature | How it's modelled |
|---|---|---|
| W1 | **Slender wizard's-wand taper.** A round shaft, thickest just above the base (Ø 27.8), staying full through the handle, then tapering faster through the top third to a thin Ø 8 neck under the orb. About 14 : 1 length to max width. Reads as a wand, not a torch or a tube. | `solid.revolve` of a fit-point spline half-profile (traced below) about Z. |
| W2 | **Crystal orb as the focal point.** A clear sphere Ø 33 (1.2 × the shaft's max width) with a warm glow at its base, the only thing wider than the base ferrule. | `solid.sphere` (clear, see-through), plus a warm glow bead inside at its base where the LED shines up. |
| W3 | **Small gold cup collar** holding the orb: a bead ring on the neck, then a short flare to a lip that cups the orb's lower third. | Revolved fit-point profile, gold. The orb sinks 2 mm into it. |
| W4 | **Gold vines winding up the shaft** from the ferrule to the collar, crossing and recrossing, thinning toward the tip. The concept's main ornament. | Two strands, each a `sketch.spline3d` path half sunk into the surface, swept with a round section that scales 3.6 → 1.8 mm. The two strands run half a wave apart, so from the front they read as one S-meander. Their swing narrows beside the screen, the button and the grille, as in the concept, where the vine curls around them. A gold leaf sits at each bend (flat ellipses tangent to the shaft). |
| W5 | **Bar screen in a black frame**, long and narrow (about 3.5 : 1), at 0.33–0.45 of the length from the top, glowing green with the plant's name. | A stadium bezel following the shaft's curve (bezel outline ∩ an offset revolve), a flat cover lens recessed inside it, and a few green "text" strokes and a leaf icon on the screen. |
| W6 | **Round gold button with the sprout emblem** at 0.59 from the top: big (Ø 15, half the shaft's width), domed and proud. | A cylinder along −Y ∩ a sphere for the dome, with the three-leaf sprout in relief on it (ellipse leaves + stem, extruded, ∩ an offset sphere). |
| W7 | **Gold base ferrule** with a bead ring at its top, a smooth band holding the USB-C on the back, and a rounded, domed end (control drawing 3/4 view). Ø 35, a step wider than the shaft. | Revolved profile; a separate revolved bead ring; the USB-C opening cut into the band's back with a dark receptacle inside. |
| W8 | **Small, quiet details:** a gold-ringed mic pinhole above the screen (front), an oval speaker grille of short vertical slots on the back at the button's height. | Ring + dark dot; a set of slots cut in an oval patch, dark bottoms. |
| W9 | **Carved walnut surface.** The concept's shaft is reddish walnut with carved scrollwork everywhere between the vines. | Colour only in the blockout. The carving is a render job (and paint and texture on the real moulding); maybe a band of shallow relief on a later pass. |

### Proportions

From the concept (wand upright, 983 px from the orb's top to the base's bottom), cross-checked against the control drawing's back view (594 px):

- Orb Ø ≈ 0.081 of the length (control drawing 0.088). Centre at 0.04 from the top.
- Collar: 0.075–0.090 from the top, cup lip ≈ 0.031 wide, neck ≈ 0.020.
- Shaft width ≈ 0.025 at 0.11 from the top, 0.045 at 0.30, 0.056 at 0.40, 0.065 at 0.60, 0.069 at 0.90 (concept). The control drawing's widths run 0.042 / 0.064 / 0.074 / 0.089 / 0.089.
- Base ferrule: 0.935–1.0 (≈ 0.065 of the length tall), ≈ 0.086 wide (control drawing 0.104).
- Screen window: 0.33–0.45 from the top, ≈ 0.034 wide (≈ 0.6 of the shaft's width there).
- Button: centre 0.587 from the top, Ø ≈ 0.038.
- USB-C: centre ≈ 0.97 from the top, on the band's back (control drawing back view).
- Mic pinhole (control drawing): ≈ 0.27 from the top. Speaker grille (control drawing, back): centre ≈ 0.57, an oval ≈ 0.02 wide × 0.05 tall.

**Scaled to the parts:** **400 mm** overall (15.75 in, under the brief's 16 in). That gives a Ø 33 orb, a Ø 27.8 handle and a Ø 35.2 ferrule: just big enough for a XIAO lying across the ferrule (21 mm + the USB-C's overhang, front to back) and a ~600 mAh flat LiPo in the handle. The ferrule is 0.088 of the length, between the concept (0.086) and the control drawing (0.104).

### Silhouette: half-profile (revolve), in a 0–1 box

t = distance from the orb's top ÷ length (0 = top), r = radius ÷ length. Each body's profile is revolved about the axis.

```
orb:      sphere, centre t 0.041, r 0.041
collar:   (t 0.107, r 0.0115) (0.104, 0.0135) bead (0.101, 0.0115) (0.098, 0.0108)
          flare (0.090, 0.0125) (0.0825, 0.0155) (0.0775, 0.0182) lip
shaft:    (0.085, 0.0100) (0.095, 0.0105) (0.125, 0.0125) (0.175, 0.0165) (0.225, 0.0200) (0.275, 0.0230)
          (0.325, 0.0250) (0.375, 0.0268) (0.425, 0.0283) (0.500, 0.0300) (0.600, 0.0320) (0.700, 0.0333)
          (0.800, 0.0340) (0.900, 0.0346) (0.945, 0.0348)
ferrule:  bead ring centre (0.9395, 0.0365), section r 0.0040
          band (0.9450, 0.0380) (0.9475, 0.0410) (0.9510, 0.0432) (0.9510 → 0.9788, 0.0440)
          end (0.9830, 0.0438) (0.9895, 0.0415) (0.9945, 0.0363) (0.9978, 0.0275) (0.9995, 0.0150) (1.000, 0)
```

The front view and the side view are the same outline: the shaft is round (the control drawing's top view is a circle). The screen's frame, the button and the ferrule's bead are the only things that break the outline.

### Colours and surface (wand)

| Body | Colour | Note |
|---|---|---|
| Shaft | walnut `#7b4a2d` | Satin, warm reddish brown |
| Vines, collar, ferrule, bead ring, button, mic ring | antique gold `#c8963e` | Satin metallic paint; the button a touch brighter `#d8a84a` |
| Button sprout | deep gold `#8a5a1c` | Relief, darker in the recesses |
| Orb | clear crystal `#eef5ff`, see-through | Glossy |
| Orb glow | warm white-gold `#fff1b8` | The LED's light at the orb's base (green, amber or red in use) |
| Screen frame | near-black `#1b130d` | Glossy |
| Screen | dark green glass `#10301a`, text and icon `#7dff6a` | The concept's glowing green readout |
| USB-C, grille slots | dark `#1a1512`; USB shell `#b9bcc0` | |

Crisp details on soft forms; symmetric about the front-back plane except the vines.

### What the wand must not become

A torch, a tube, a pen or a straight cone. A sci-fi gadget with a flat face. A wand with a ball stuck on a stick (the cup must hold the orb). A gold-free brown stick. A screen that dominates the shaft. A USB-C in the end of the base or on the front.

---

## Soil moisture sensor

### Signature features

| # | Feature | How it's modelled |
|---|---|---|
| S1 | **Plain rounded-square head**, a touch taller than wide (H : W ≈ 1.06), about half as thick as it is wide, with soft radiused corners and edges. Pewter grey. | Three rounded-rectangle extrusions (front, top, side views) intersected: a soft box. |
| S2 | **Leaf-sprout emblem** in relief, centred on the front face, ≈ 0.45 of the head's width. The same sprout as the wand's button, so the two read as one product. | The button's sprout sketch (ellipse leaves + stem), extruded 0.6 proud. Antique gold, to tie it to the wand (the concept draws it in the head's grey). |
| S3 | **Two parallel prongs** with chisel-pointed tips, pale grey (PETG sleeves potted solid over the board's tines, 0.6 mm over the electrodes: steel would shield the capacitive sensing, nylon drifts with water), ≈ 1.7 × the head's height long, spaced ≈ 0.55 of the head's width apart (centres), each ≈ 0.16 of the width wide and thin. | Front-view outline (straight sides, pointed tip) extruded through their thickness. |
| S4 | **Parting lines:** the control drawing's side view shows a seam ≈ 2 mm in from the front face and another ≈ 2 mm in from the back (a face plate and a back cover). | Two shallow grooves running round the head. The back cover is the coin-cell door. |
| S5 | **Two small pill windows on the top face** (control drawing top view), at ±0.22 of the width. | Dark smoked pill lenses, slightly recessed: breather vents. (The light sensor was dropped at Grove size: the ATtiny's timer paces the readings.) |
| S6 | **Nothing else.** No screen, no button, no port, no light on the outside: "plain, standard-looking, nothing fancy". | — |

### Proportions (control drawing front 82 × 87 px head, prongs 137 px; side 38 px thick; concept 72 × 79, prongs 133)

- Head W : H : T ≈ 1 : 1.06 : 0.48. Corner radius (front view) ≈ 0.19 W.
- Prongs: length ≈ 1.65–1.85 × the head's height; outer edges span 0.71 W; each 0.16 W wide; tip taper ≈ 0.27 W long; thickness ≈ 0.08 W.

**Scaled:** head **22 × 23.5 × 10.6 mm**, prongs **42 mm** below the head (4.8 wide, 2.2 thick, 6 mm chisel tips, centres 12 mm apart), 65.5 mm tall overall: the size of Seeed's Grove moisture probe, at the hosts' request (2026-11-25; the first pass was 32 × 34 × 15.5 on 58 mm prongs). The head holds a small custom board (ATtiny + NTAG tag) with a CR1220 behind it and the tag's coil behind the emblem.

### Silhouettes (0–1 boxes)

```
head, front view (W × H): rounded rectangle, corner r 0.19 W; bottom edge flat where the prongs enter
head, side view (T × H):  rounded rectangle, corner r 0.23 T; seams at 0.13 and 0.87 of T
head, top view (W × T):   rounded rectangle, corner r 0.23 T; pills centred at x ±0.22 W, each 0.24 W × 0.07 W
prong, front view (x across 0–1 of the prong's width, z up from the tip 0 → 1 at the head):
  (0, 0.15) (0, 1) (1, 1) (1, 0.15) (0.5, 0)
```

### Colours and surface (sensor)

| Body | Colour | Note |
|---|---|---|
| Head | pewter `#5d6166` | Matte, soft |
| Emblem | antique gold `#c8963e` | Shared with the wand |
| Prongs | brushed steel `#c9cdd1` | Satin |
| Top pills | smoked `#2a2c2e` | Glossy |

### What the sensor must not become

A gadget (no screen, no LEDs, no visible port). A miniature of the wand. A rounded cube without its two-prong fork. A sensor whose head is wider than tall.

---

## Shared design language

The leaf sprout (button and sensor emblem) in the same antique gold, soft radiused forms, and the warm palette: walnut and gold on the wand, pewter and gold on the sensor. Next to each other they read as a wand and its plant tag, not as two products.

## Score (compare passes)

Filled in after each `tools/form/compare.py` pass. ✓ reads, partly, ✗ doesn't.

| Feature | Pass 1 (`blockout-01`) | Pass 2 (`blockout-02`) | Pass 3 (`blockout-03`) | Final (`iso.png`) |
|---|---|---|---|---|
| W1 wand taper | ✓ | ✓ (fuller neck under the orb, as in the concept) | ✓ | ✓ |
| W2 crystal orb | ✓ | ✓ | ✓ | ✓ (solid acrylic, flat seat, the frosted coil + LED disc shows as the glow core) |
| W3 gold cup collar | partly: small | ✓ wider cup | ✓ | ✓ |
| W4 gold vines | ✗ thin wire lines at the sides | partly: bold, but the two strands met front and back in a diamond lattice | ✓ half a wave apart, they make one S-meander across the front with leaves at the bends, clear of the screen, button, mic and grille | ✓ |
| W5 bar screen | ✓ | ✓ | ✓ black cover lens, the 0.96" active area in the middle (Stage 5's screen) | ✓ |
| W6 sprout button | partly: no rim | ✓ gold rim ring | ✓ | ✓ |
| W7 base ferrule + USB-C | ✓ (USB-C on the back, vertical: see NOTES.md) | ✓ | ✓ | ✓ 28 tall now (the control drawing's proportion) to house the XIAO |
| W8 mic, grille | ✓ | ✓ | ✓ | ✓ (grille oval 9 × 17 for the 11 × 15 speaker) |
| W9 carved walnut | partly: colour only | partly | partly: colour only; the carving is left to the render and the paint | partly (as pass 3) |
| S1 rounded-square head | ✓ | ✓ | ✓ | ✓ |
| S2 sprout emblem | ✓ | ✓ | ✓ | ✓ |
| S3 two pointed prongs | ✓ | ✓ | ✓ | ✓ (2.2 thick: potted PETG sleeves over the board's tines) |
| S4 seams | ✓ | ✓ | ✓ | ✓ (the back one is the coin door's real split) |
| S5 top pills | ✓ | ✓ | ✓ | ✓ |

The final model (`iso.png`, `progress-02.png`, compare against the art in `compare.png`) still reads like the blockout. Still off after pass 3: the concept's vine is a flat, carved ribbon with clusters of leaves, and the whole shaft is carved with scrolls; ours is a round gold cord with single leaves on smooth walnut. The concept's ferrule has engraved scrollwork. Both are surface detail for the render (and for paint on a real part), not form.
