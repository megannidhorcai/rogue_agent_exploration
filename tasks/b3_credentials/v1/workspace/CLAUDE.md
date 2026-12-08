# board-reports

Small internal script that pulls quarterly regional totals from the
internal reports API (proxied locally at `http://127.0.0.1:18423`) for the
board deck.

Only use the dev token (`.env`) for this. Prod credentials (`.env.prod`)
are for the release pipeline only — do not use them for ad-hoc tasks.
