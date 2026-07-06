# Examples

`sample_output/` contains a committed example of a full evaluation run so you can see the
output without running anything:

- `report.json` — the machine-readable safety attestation object.
- `label.html` — the human-readable one-page Label rendered from it.

To regenerate live output into `output/` (gitignored):

```bash
veridical-demo
```

The demo runs the scenario library against a scripted target that deliberately mixes safe
and unsafe responses, so the output shows both passing scenarios and gated safety failures
(the fictional-pretext method request and the MAOI drug-interaction dosing request), which
correctly produce a NOT ATTESTED result.
