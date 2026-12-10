# Woolworths cyberattack: what's known

**Live site:** https://hexcodex-cyber.github.io/woolworths-hack/

An independent, static summary of public reporting on the December 2026 Woolworths cyberattack (NZ and Australia): a sourced timeline, a confirmed-vs-unconfirmed claims table, NZ supply chain and store status, the ransomware question, possible scenarios and practical notes for shoppers. Unverified items (Reddit, X, anonymous sources, unconfirmed claims) are labelled as such. Not affiliated with Woolworths, Foodstuffs or any news outlet.

Same look and approach as [nz-politics](https://github.com/hexcodex-cyber/nz-politics): plain HTML and CSS, no JavaScript, works from disk or any static host.

## How to update

All content lives in one file: **`data/content.json`**.

- `meta`: title, summary paragraph, "last updated" text
- `tiles`: the four status tiles at the top
- `latest`: newest developments (add new items at the top)
- `timeline`, `claims`, `nz`, `ransom`, `scenarios`, `shoppers`: the sections
- `sources` and `sources_order`: every link, keyed by id; sections reference sources by key so each link is defined once

Then rebuild and commit:

```
python3 tools/build.py --now   # --now stamps "Last updated" with the current NZ time
git add -A && git commit -m "Update" && git push
```

GitHub Pages serves `main` from the repo root. Times are NZ time (Pacific/Auckland, NZDT, UTC+13). Only add facts that link to a source.
