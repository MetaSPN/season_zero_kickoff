# Run sheets (PREREG-001 M3)

One JSON file defines one broadcast day of one stream. Changing the file is the only way to change the programme (A2). The playout (M5, not built yet) will read the sheet and nothing else.

```
python3 -m broadcast.runsheet validate <sheet.json> [--require-approval]
python3 -m broadcast.runsheet fill --date YYYY-MM-DD --title "<stream title>" --rotation <sha256> ... --out <sheet.json>
python3 -m broadcast.runsheet digest <sheet.json>
```

## Format (schema 0.1)

```json
{
  "schema_version": "0.1",
  "sheet_id": "RS-2026-12-29",
  "broadcast_date": "2026-12-29",
  "stream": {"title": "the stream's public title"},
  "day_length_s": 86400,
  "fallback": {"sha256": "<full digest of an approved asset>"},
  "approval": {"by": "Leo Guinan", "at": "2026-12-28T15:40:00-05:00"},
  "prep": {"started_at": "2026-12-28T15:00:00-05:00", "stopped_at": "2026-12-28T15:40:00-05:00"},
  "segments": [
    {"start_s": 0, "length_s": 1201, "in_s": 0, "kind": "approved",
     "asset": {"sha256": "<full digest>", "title": "The First Broadcast"}}
  ]
}
```

- **Kinds**, exactly one per segment:
  - `approved`: existing approved programming, on its first pass in this sheet.
  - `replay`: a deliberate replay. Every pass of an asset after its first in the sheet must be `replay`.
  - `new`: newly produced programming. Refused for an asset the catalog records as already released.
  - `fallback`: the sheet's declared fallback asset, played on purpose.
- **Refused:** gaps; overlaps; any total other than 86,400 s; digests that are prefixes, unapproved or awaiting approval; segments that run past the end of their asset.
- `approval: null` is a warning. With `--require-approval` it is an error. Nothing airs without Leo's approval.
- `prep` records Leo's start and stop times for A3. The validator reports the minutes.
- `sheet_sha256` (from `digest`) is the sha256 of the sheet's canonical JSON. Playout logs will carry it with the pass number.

Approved assets and their durations come from `broadcast/catalog/reuse-tier.json`. The validator checks identity on paper only: it doesn't see the files. M5 must hash each file on the host before sending it.

## Samples

`samples/sample-a.json` and `samples/sample-b.json` loop the six approved assets with full digests, in opposite orders, under different titles. Both validate and cover 24 h (the M3 test). They are **not approved for air** (`approval: null`); they exist for the validator test and for the A2 demonstration once M5 exists.

Known limit: Episode 02 v2 (the posted cut) has only a partial digest on record, so no sheet can include it yet.
