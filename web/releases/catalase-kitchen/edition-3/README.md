# Catalase in the Kitchen - Edition 3

Randall S. Young. Reviewed and illustrated December 13, 2026.

The 16-page guide revises the author-supplied Edition 2, keeps the foam / floating-disk / pressure progression, and includes recording sheets, sources, and an explicit critical review. The procedures remain proposed: no bench validation or measured ATLAS trial is claimed.

## Published artifact

- `web/atlas/catalase-fem/downloads/kitchen-edition-3/Catalase_in_the_Kitchen_Edition_3.pdf`
- Embedded in `web/atlas/catalase-fem/open-lab/index.html#kitchen-guide`.
- The existing Open Lab v1.1 package is a separate preserved release.

## Rebuild

Python 3 with ReportLab and Pillow; DejaVu Sans fonts under `/usr/share/fonts/truetype/dejavu/`.

Run `python web/releases/catalase-kitchen/edition-3/build_guide.py` from the repository root. The output goes directly to the public downloads folder. Regenerate its adjacent SHA256SUMS.txt after changing the PDF. Render and inspect all pages before publishing.

## Provenance and scientific scope

The author described developing the source guide and illustrations using Gemini and Claude. ChatGPT assisted with this edition's critique, calculations, revisions, illustration adaptation, and layout. `assets/` holds the final adapted conceptual artwork. `source/` preserves the supplied source materials **for provenance only**; Edition 2 contains superseded instructions and is not the current protocol.

Major revisions include no yeast-viability inference from fizz; qualified heat controls and source comparisons; proxy rather than chemical-rate labels for foam and disks; consistent stock preparation and timing; no vinegar/peroxide pH experiment; full-reaction pressure sizing; explicit absolute-versus-gauge pressure and equipment requirements; and corrected captions without universal heat thresholds or peptide-chain breakage.

All numerical pressure predictions are calculations. The pressure method requires a qualified, rated apparatus and a pilot. Original illustrations and adapted illustrations are conceptual, not data or verified atomic structures.
