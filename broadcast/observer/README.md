# Outside observer (PREREG-001)

The playout log is the host's own account. It is **not** evidence of what viewers received. This tool records that evidence from a machine that is not the host, by pulling the public stream the way a viewer would. Leo chose where it runs on 2026-12-27 (R-20261227-001): **locally on his machine**.

It needs only Python 3.9+ and ffmpeg/ffprobe. For an X broadcast page it also needs `yt-dlp`.

## Run it (Leo's machine)

```sh
git clone -b goal/request-queue https://github.com/MetaSPN/season_zero_kickoff.git
cd season_zero_kickoff

# The public HLS on radio.metaspn.network: one 4-second sample a minute until Ctrl-C
python3 -m broadcast.observer observe \
  --url https://radio.metaspn.network/hls/index.m3u8 \
  --out ~/future-radio-observer/radio-hls --label "radio.metaspn.network HLS"

# An X broadcast, as a viewer gets it (untested: X may refuse yt-dlp)
pip install yt-dlp
python3 -m broadcast.observer observe --via yt-dlp \
  --url https://x.com/i/broadcasts/<id> \
  --out ~/future-radio-observer/x --label "X, private second source"
```

Leave it running for the whole soak or acceptance run (a laptop must not sleep: on macOS, prefix with `caffeinate -i`). Each sample adds one line to `observations.jsonl` and one JPEG still to `frames/`. Expect about 100 KB a minute.

Each sample records:
- the time in ET and UTC, and the capture's start and end;
- whether it played and, if not, at which stage it failed (`resolve` or `capture`). Failures are recorded, never retried away;
- the HLS media sequence, and `advancing: true/false` against the previous sample. A stream whose sequence stops advancing is stalled, even if it still answers;
- the codecs, size and frame rate a decoder saw, the decode errors and the mean audio level;
- one 256-bit picture hash per second, and a still with its sha256.

It never reads anything on the host, and it holds no keys.

## Match it to the run sheet

Afterwards, wherever the observer folder, the host's playout log and the approved assets are together (for example the studio session):

```sh
python3 -m broadcast.observer match \
  --observations ~/future-radio-observer/radio-hls \
  --playout-log <host log>.jsonl --assets <approved assets dir> --out match.json
```

The matcher estimates one stream delay for the whole run (the median over samples that match any claimed asset), then judges every sample at that delay, ±4 s. The possible verdicts are:
- `matches_host_log`: what a viewer saw is the asset the host says it was playing;
- `mismatch`;
- `no_host_claim`;
- `not_playable`;
- `asset_missing`.

Use `--latency` when the delay was measured independently. The estimate cannot tell a host log that is wrong by a fixed offset from a long delay. Delays over 45 s are flagged.

## Tested

- `broadcast/tests/test_observer.py`: a true log matches, a swapped log at a known delay mismatches, and an unreachable stream is recorded rather than raised.
- In the studio session on 2026-12-27, against a live local HLS stream made from two assets:
  - with the true host log, 6 of 6 samples matched, with an estimated delay of 7.2 s;
  - with the claims swapped and the delay given, 5 of 6 mismatched.
- Against the real `https://radio.metaspn.network/hls/index.m3u8` at 16:49 ET on 2026-12-27, from the cloud session:
  - the sample played: H.264 High 1280×720 at 30 fps, AAC 48 kHz, no decode errors, −20.9 dB;
  - the still shows the station 0 "THE HOUR" scene, slot 16.

  That stream is station 0's existing programme, not the M5 playout, so there was no run sheet to match against.
