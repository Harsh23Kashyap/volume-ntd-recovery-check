# UI spec: vertex sheet

## Audience and job
A reader who knows matrix factorization, likely a signal processing researcher, who wants to know in one screen what the paper claims about identifiability, how far our reimplementation agrees, and whether a single failed trial really is a volume problem. Job: read the question and both results, open one real trial, compare its single start with its 10 restarts, and export the trial record.

## Visual direction from the research object
The paper picks each factor as the nonnegative matrix of largest volume, and identifiability rests on each column touching enough zero facets. The object on screen is the log-volume of a factor: one number per mode for the true factor and one for the returned factor. The signature is a three-mode log-volume rule: one horizontal number line per mode with a hollow mark for the truth and a solid accent mark for the returned factor, the gap between them drawn as an accent segment. When the returned mark sits to the right of the truth, the criterion preferred the wrong factor; that is the whole story of the failures, readable without a legend. The page looks like a lab sheet for a vertex check: ruled hairlines, mono figures, warm paper.

## Type pairing
- Headings: Iowan Old Style (system serif fallback: Palatino, Georgia), weight 500.
- Text and controls: Helvetica Neue (system sans fallback), weight 400 and 500.
- Figures, trial ids, densities: Menlo with tabular figures.
- Scale: 0.875, 1, 1.25, 1.75, 2.25 rem. Line height 1.55 body, 1.2 headings.

## Palette with contrast
Light: paper #faf7f2, ink #1f1a14, muted ink #5a5048, hairline #ddd4c8 for decoration and rule line #8c7f70 for lines that carry meaning, accent #994c00 (burnt sienna, used for the returned mark, the gap and the primary action only). Dark: paper #17130f, ink #f1ebe3, muted #bdb2a6, hairline #3a322b, rule line #8a7c6e, accent #f0a35e. Every text and line pair is declared in palette.json and checked by `prt contrast`; all text pairs are at least 4.5:1, UI lines at least 3:1.

## Spacing
4px base; steps 4, 8, 12, 16, 24, 32, 48, 64. Sections separated by 48; items inside a group by 8 to 12. One content column of at most 72rem; the first screen splits 7 to 5.

## Layout archetype
Vertex sheet split. First screen: left column holds the question, the paper's Fig. 3 reading, our primary count with the restart control, and the one action (open the trial bench); right column holds one saved trial (density 0.80, a failed single start) drawn as the three-mode rule. Below: "The paper" beside "Our study", each under a heading that names its own setting. Then the trial bench (the one application view) with the one measured chart. Then closed disclosures: reproduction, methods, limits, evidence, sources and licenses.

## Signature visualisation
SVG, three rows (mode 1, 2, 3). Each row: a hairline axis spanning the min and max of both log-volumes with padding, a hollow ink circle for the truth, a solid accent circle for the returned factor, and an accent segment between them. Labels in Menlo give the two values. Accessible name: a sentence stating, for each mode, which factor has the larger log-volume.

## Measured chart
One dot chart: success share by density, densities 0.70 to 0.95 on the x axis, share 0 to 1.0 on the y axis. Our counts as solid accent dots labelled "n of 39"; the paper's Fig. 3 readings at 0.80, 0.85 and 0.90 as hollow ink rings. Every label comes from claims.json. A text table follows the chart for screen readers.

## Control states
Buttons: hairline border, ink text; hover fills paper one step darker; active presses 1px; focus ring 3px accent outline with 2px offset; disabled at 50% ink with no hover. Selects and radio-style density buttons use the same rules; the selected density carries aria-pressed and an accent underline. Minimum 44px target.

## Motion
One user-started step-through in the bench: "Step through densities" walks the six densities once (finite), pausable, stops when the tab is hidden, and is replaced by a static note under reduced motion. No load animation, no hover scaling.

## Copy tone
Plain, specific, sentence case, no exclamation marks. Every count has its denominator. The difference from Fig. 3 is called a difference in setup and sits in the study section, never in the headline.

## References used
1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): decided one accent used for one meaning, sentence case labels, mono tabular figures, no gradients or glows.
2. Fig. 3 of the paper (success rate against density): decided the measured chart keeps the paper's axes so the two readings can be laid over one another.
3. Edward Tufte's dot-dash and range-frame plots: decided the hairline number line with two marks instead of bars for the signature.
4. Printed lab notebooks with ruled lines: decided the warm paper, hairline rules and the split sheet layout.
