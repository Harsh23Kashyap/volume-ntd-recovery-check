# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at as images: desktop-home.png from the first QA run, and phone-text-250.png and tablet-text-200.png (cropped to the lead and the study section) from the passing run. 3 of 3 allowed.

## Signs checked and what was found
- Surfaces and color: one warm paper surface, one accent (#994c00 light, #f0a35e dark) used for the returned-factor mark, the gap segment, our chart dots and the two primary actions. No gradients, glows, blobs or glass. None found.
- Type: headings in Iowan Old Style at weight 500, sentence case throughout, figures in Menlo with tabular numbers, no italic emphasis, no tracked uppercase labels. None found.
- Icons: none used; no emoji. None found.
- Spacing: 4px scale steps; sibling cards share one padding. Found on the first run: the sheet and the lead figure kept desktop padding on a phone at 250% text, which squeezed the sheet heading. Fixed with smaller padding below 52rem.
- Copy: no greeting, hype or exclamation marks; every count has its denominator. Found: the chart table said "not stated in the claims" for densities without a Fig. 3 value, which reads as internal wording. Changed to "not shown".
- Components: one chart with one highlight color and hollow rings for the paper; no badges or pills. Found: the bench's volume rule scaled with the column and grew to oversized marks on desktop, with value labels inside the SVG that did not grow with page text and overflowed at tablet width. Fixed: the rule is capped at 34rem and the values moved into a table under it.
- Motion: one user-started, finite step-through; hidden under reduced motion with a note. Found on the first run: the Step and Pause buttons stayed visible under reduced motion because the button display rule overrode the hidden attribute. Fixed with a global [hidden] rule.
- Template look: the first screen is a split with the question and both results on the left and a saved trial's three-mode log-volume rule on the right, drawn from the paper's own object, not a generic hero.

## Result
QA after the fixes: 40 of 40 checks pass (qa/qa-report.json); earlier reports are in qa/history/.
