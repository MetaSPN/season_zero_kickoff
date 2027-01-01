# Playout (PREREG-001 M5, first build)

This is built and tested in the studio session only. **M5's test, a 2-hour soak on the stream host with a forced restart, has not been run.** The host isn't reachable from the freeze session; see the runbook decisions.

```
# On the host: the RTMP URL with its key lives in an environment variable and never reaches the log
export FR_SINK='rtmps://…/<key>'
python3 -m broadcast.playout run --sheet <approved sheet.json> --assets /srv/future-radio/assets \
    --sink-env FR_SINK --log /srv/future-radio/logs/<stream>.jsonl

# Private check, written to files instead of a stream
python3 -m broadcast.playout run --sheet <sheet.json> --assets <dir> --sink-file out/check \
    --log out/check.jsonl --allow-unapproved --max-segments 4

# Soak test: kill the sender once after 30 minutes
python3 -m broadcast.playout run … --kill-sender-after 1800
```

- **Before anything is sent**, the playout validates the sheet (with Leo's approval required unless `--allow-unapproved`), then hashes every file under `--assets`. It refuses to start if any digest in the sheet, or the fallback, has no matching file.
- **One sender for the whole run.** A single ffmpeg process holds the RTMP connection. Each segment is decoded by its own ffmpeg at real time (`-re`), re-encoded to 1280×720 30 fps H.264 + AAC, and fed to the sender over a pipe. Timestamps continue across segments.
- **Loops until stopped**, or until `--passes N` is reached. Pass 1 logs each segment with its sheet kind. Every later pass is logged as `replay`, with the original `sheet_kind` kept.
- **Auto-restart.** If the sender dies, an `outage_start` is logged. The sender is restarted with backoff (1 s, doubling to 30 s), then `outage_end` is logged with the seconds lost. The segment resumes at its scheduled position, so the programme doesn't drift.
- **Fallback.** If a decoder fails, `decoder_failed` and `fallback_start` are logged, and the fallback asset fills the rest of the slot.
- **Log:** JSON lines, each with the stream title, sheet id, `sheet_sha256`, pass, segment, kind, asset digest and a wall-clock time. This is the host's own account. It is **not** evidence of what viewers received; that needs the outside observer.

Tested here (`broadcast/tests/test_playout.py`, with generated 4-second assets and a file sink):
- two different sheets played by the same code, each with its own log;
- refusal of an unapproved sheet and of a missing asset;
- a forced sender kill, logged and recovered.

Not yet known: CPU headroom on the host for a real-time 720p re-encode, X's behaviour when the sender reconnects, and real-time drift over 24 h.
