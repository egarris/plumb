Closes #

## What changed

## Acceptance criteria

Copy each criterion from the card and point to its evidence (a test name, report path, link, or file).

- [ ] Criterion: evidence

## Eval impact

- [ ] This change can't affect agent behavior
- [ ] Suite rerun (`dev`, or `full` if this closes a card): `results/<timestamp>/report.md`, with the `plumb eval compare` output against `results/<baseline>/report.md` pasted below (paired difference, and every scenario that moved)
- [ ] This change touches `config/models.toml`, and the suite rerun above covers the new model

## Definition of done

- [ ] Every acceptance criterion is ticked with evidence
- [ ] By-hand card only: the core logic was written without a coding agent (files: )
- [ ] CI is green
- [ ] An ADR is added if a decision weighed real alternatives
- [ ] Actual (h) is updated on the board
