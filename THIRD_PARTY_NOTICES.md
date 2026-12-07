# Third-party notices

## Unslop (design review checklist)
- Author: Damir Sokolovsky (https://heydamir.design/unslop).
- License: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), commit 620163e.
- Used for: the list of signs checked in website/UNSLOP_REVIEW.md. No text of it is copied into the site; the review records which signs were checked and what changed.

## Build tools
- Vite and TypeScript are installed by npm as development dependencies of website/ and are not shipped in website/dist/ beyond the code Vite emits. Their licenses (MIT and Apache 2.0) ship inside website/node_modules/.

## Python dependencies
- numpy 2.2.6 and scipy 1.15.3 (BSD 3-Clause) and pytest 8.3.5 (MIT) are installed by uv from environment/uv.lock and are not copied into this repository.

## The paper
- Y. Sun and K. Huang, "Volume-Regularized Nonnegative Tucker Decomposition with Identifiability Guarantees", IEEE ICASSP 2023. No text, figure or code of the paper is copied into this repository; the site restates its method in our own words and cites it.
