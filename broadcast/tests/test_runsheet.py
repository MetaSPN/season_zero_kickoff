import copy
import json
import unittest
from pathlib import Path

from broadcast.runsheet.runsheet import DAY_S, canonical_digest, fill, load_catalog, validate

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = ROOT / "broadcast/runsheet/samples"


def _cat() -> dict:
    a, b, c = "a" * 64, "b" * 64, "c" * 64
    return {
        "approved": {
            a: {"title": "A", "duration_s": 600, "released_et": "2026-12-19T09:12"},
            b: {"title": "B", "duration_s": 300},
        },
        "pending": {c},
        "prefix_only": [],
    }


def _sheet(cat: dict) -> dict:
    return fill("2026-12-29", "Test stream", ["a" * 64, "b" * 64], cat)


class RunSheetTests(unittest.TestCase):
    def errs(self, sheet: dict, cat: dict, **kw) -> str:
        r = validate(sheet, cat, **kw)
        self.assertFalse(r["valid"], r)
        return " | ".join(r["errors"])

    def test_samples_validate_and_cover_24h(self) -> None:
        cat = load_catalog(ROOT)
        digests = set()
        for name in ("sample-a.json", "sample-b.json"):
            sheet = json.loads((SAMPLES / name).read_text())
            r = validate(sheet, cat)
            self.assertTrue(r["valid"], r["errors"])
            self.assertEqual(r["covered_s"], DAY_S)
            self.assertEqual(sum(r["seconds_by_kind"].values()), DAY_S)
            digests.add(r["sheet_sha256"])
        self.assertEqual(len(digests), 2, "the two samples must differ (A2)")

    def test_fill_marks_first_pass_approved_then_replay(self) -> None:
        cat = _cat()
        s = _sheet(cat)
        r = validate(s, cat)
        self.assertTrue(r["valid"], r["errors"])
        self.assertEqual([x["kind"] for x in s["segments"][:3]], ["approved", "approved", "replay"])
        self.assertEqual(s["segments"][-1]["start_s"] + s["segments"][-1]["length_s"], DAY_S)

    def test_gap_overlap_and_length_refused(self) -> None:
        cat = _cat()
        s = _sheet(cat)
        g = copy.deepcopy(s); g["segments"][1]["start_s"] += 5
        self.assertIn("gap of 5 s", self.errs(g, cat))
        o = copy.deepcopy(s); o["segments"][1]["start_s"] -= 5
        self.assertIn("overlaps", self.errs(o, cat))
        short = copy.deepcopy(s); short["segments"].pop()
        self.assertIn("(short)", self.errs(short, cat))
        d = copy.deepcopy(s); d["day_length_s"] = 3600
        self.assertIn("day_length_s must be 86400", self.errs(d, cat))

    def test_digests_must_be_full_and_approved(self) -> None:
        cat = _cat()
        s = _sheet(cat)
        p = copy.deepcopy(s); p["segments"][0]["asset"]["sha256"] = "a" * 8
        self.assertIn("prefix is refused", self.errs(p, cat))
        w = copy.deepcopy(s); w["segments"][0]["asset"]["sha256"] = "c" * 64
        self.assertIn("awaiting approval", self.errs(w, cat))
        u = copy.deepcopy(s); u["segments"][0]["asset"]["sha256"] = "d" * 64
        self.assertIn("not in the approved catalog", self.errs(u, cat))

    def test_kinds(self) -> None:
        cat = _cat()
        s = _sheet(cat)
        k = copy.deepcopy(s); k["segments"][0]["kind"] = "loop"
        self.assertIn("kind must be exactly one of", self.errs(k, cat))
        r1 = copy.deepcopy(s); r1["segments"][0]["kind"] = "replay"
        self.assertIn("cannot be 'replay'", self.errs(r1, cat))
        r2 = copy.deepcopy(s); r2["segments"][2]["kind"] = "approved"
        self.assertIn("must be 'replay'", self.errs(r2, cat))
        n = copy.deepcopy(s); n["segments"][0]["kind"] = "new"
        self.assertIn("is not 'new'", self.errs(n, cat))
        f = copy.deepcopy(s); f["segments"][1]["kind"] = "fallback"
        self.assertIn("declared fallback asset", self.errs(f, cat))

    def test_segment_cannot_run_past_its_asset(self) -> None:
        cat = _cat()
        s = _sheet(cat)
        s["segments"][1]["in_s"] = 10
        self.assertIn("runs past the end", self.errs(s, cat))

    def test_approval_and_prep(self) -> None:
        cat = _cat()
        s = _sheet(cat)
        self.assertTrue(validate(s, cat)["valid"])
        self.assertIn("approval is null", self.errs(s, cat, require_approval=True))
        s["approval"] = {"by": "Leo Guinan", "at": "2026-12-28T15:40:00-05:00"}
        s["prep"] = {"started_at": "2026-12-28T15:00:00-05:00", "stopped_at": "2026-12-28T15:40:00-05:00"}
        r = validate(s, cat, require_approval=True)
        self.assertTrue(r["valid"], r["errors"])
        self.assertEqual(r["prep_minutes"], 40.0)
        s["prep"]["stopped_at"] = "2026-12-28T14:00:00-05:00"
        self.assertIn("prep needs", self.errs(s, cat))

    def test_digest_is_stable_and_changes_with_the_sheet(self) -> None:
        cat = _cat()
        s = _sheet(cat)
        self.assertEqual(canonical_digest(s), canonical_digest(json.loads(json.dumps(s))))
        t = copy.deepcopy(s); t["stream"]["title"] = "Other"
        self.assertNotEqual(canonical_digest(s), canonical_digest(t))


if __name__ == "__main__":
    unittest.main()
