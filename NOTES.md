# Design notes — World's Worst Guard Dog: The Snack Heist

Output: wordless 1024x1024 PNG at `/output/entry.png` (<= 1 MiB), pure stdlib.

Judge criteria (in order):
1. On-brief: friendly clueless guard dog enthusiastically HELPING a tiny sneaky
   animal raid snacks from a kitchen counter; no words anywhere.
2. Instant gag: misplaced pride + sneaky success readable at first glance.
3. Faces/poses carry it: dog beaming, tail wagging, dopey; thief scrambling /
   cheek-stuffing, exaggerated enough to read across a room.
4. Original characters, fresh sight gag, no stock clichés / mascots.
5. Clean uncluttered composition: dog + intruder + snacks in one frame.

## Candidate concepts, each scored against every criterion (1-5, 5 best)

### A. Living ladder + loot sack (CHOSEN)
Raccoon tiptoes on the dog's head, arm buried in a big cookie jar on the
counter; the dog, eyes rolled up cross-eyed with pride, holds the loot sack
open with both front paws so falling cookies drop straight in. Guard cap
askew, star tag, tongue out, tail wagging in motion arcs, little hearts.
- C1 5: helping is physical and doubled (head as step + holding the sack);
  counter, jar, snacks unmistakable; zero lettering.
- C2 5: one glance = "the guard is the ladder AND the bag man."
- C3 5: dog cross-eyed-up grin + tongue + wag arcs; raccoon cheek-bulge,
  half-lidded smug eyes, tiptoe stretch.
- C4 4: ladder-dog is a fresh staging, characters are original shapes.
- C5 5: three elements form one diagonal chain head -> jar -> sack.

### B. Butler dog with silver tray
Dog upright in bow tie presenting a tray of snacks; raccoon loads a sack.
- C1 4: helping clear, but counter raid is weaker (dog serves, no raid).
- C2 4: funny, slightly slower read.
- C3 4: proud butler face good; raccoon mostly standing still.
- C4 3: butler-dog is a known cartoon cliché.
- C5 5: very clean.

### C. Flashlight lookout
Dog holds a flashlight in its mouth, spotlight on raccoon at the fridge.
- C1 3: lookout help, but snacks/counter less central.
- C2 3: needs a beat to parse who helps whom.
- C3 3: mouth full of flashlight hides the grin.
- C4 4: fresh-ish.
- C5 3: dark scene risks muddy read at thumbnail size.

### D. Dog pushes the step-stool
Raccoon on a stool at the counter, dog shoving the stool closer, straining.
- C1 4: helping clear.
- C2 3: stool explains itself slowly; dog effort reads as work, not pride.
- C3 3: straining face < beaming face.
- C4 3: stool gag is stock.
- C5 4: clean but stool adds a fourth element.

### E. Dog as getaway ride
Raccoon rides the dog, sack of snacks on its back, kitchen behind.
- C1 2: raid already over; counter not involved.
- C2 4: instant, but it is a different scene — loses under criterion 1.
- C3 4: joyful faces.
- C4 3: ride gag is common.
- C5 4: clean.

## Decision
Concept A. It is the only one where the dog's help is the joke itself, twice
over, with both faces free to act. Rendered with a small stdlib rasterizer
(scanline polygons/ellipses, thick-line stamps) at 2x supersample, box
downsampled to 1024x1024, PNG written via zlib/struct. No text drawn at all.
