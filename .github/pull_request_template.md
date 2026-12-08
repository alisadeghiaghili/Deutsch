<!-- Thanks for contributing! Keep the PR focused (POLICY §8.3: one PR ≈ one week of work). -->

## What this PR does

<!-- One focused change. Link the ROADMAP item or issue if there is one. -->

## Type

- [ ] `content:` — linguistic/content change
- [ ] `fix:` — correction
- [ ] `docs:` — documentation
- [ ] `chore:` / `ci:` / `refactor:` — tooling

## Checklist (POLICY §9 — Definition of done)

- [ ] `npm run gates` passes locally (validator + duplicates + TSV drift)
- [ ] `npm run lint` passes
- [ ] TSVs regenerated if any vocabulary/verb table changed (`npm run export:tsv`)
- [ ] No invented plurals, fake verbs, or mixed-script Persian glosses (POLICY §2)
- [ ] Gender emoji / Class / Frame cells match the forms shown
- [ ] README measured counts updated if content size changed
- [ ] CHANGELOG updated if the change is user-visible
- [ ] Version impact stated below (POLICY §8.3)

## Version impact

<!-- MAJOR / MINOR / PATCH and why (POLICY §1) -->