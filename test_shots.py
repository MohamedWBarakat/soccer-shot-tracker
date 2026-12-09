import csv
from pathlib import Path
import tempfile
import unittest
from shots import add_shot,read_shots,summarize,wilson,parse_shot
from server import application,grouped

class ShotTests(unittest.TestCase):
    def test_sessions_and_drills_survive_round_trip_and_filters(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"my.csv"
            add_shot(p,"2026-12-01",12,"weak","1")
            add_shot(p,"2026-12-08",12,"weak","0","first-touch")
            shots=list(read_shots(p))
            self.assertEqual(shots[1].session,"2026-12-08")
            self.assertEqual(shots[1].drill,"first-touch")
            self.assertEqual(summarize(shots,session="2026-12-01")[12,"weak"],[1,1])
            self.assertEqual(len(grouped(shots)),2)

    def test_legacy_four_column_file_migrates_without_losing_rows(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"my.csv";p.write_text("session,distance_m,foot,on_target\n2026-12-01,12,weak,1\n")
            add_shot(p,"2026-12-08",8,"dominant","0")
            rows=list(read_shots(p));self.assertEqual(len(rows),2);self.assertEqual(rows[0].drill,"standard")

    def test_small_perfect_sample_still_has_wide_uncertainty(self):
        lo,hi=wilson(2,2);self.assertLess(lo,.4);self.assertAlmostEqual(hi,1)
        self.assertGreater(wilson(20,20)[0],lo)

    def test_pitch_distance_must_match_coordinates(self):
        row={"session":"2026-12-01","distance_m":"12","foot":"weak","on_target":"1","x_m":0,"y_m":20}
        with self.assertRaisesRegex(ValueError,"does not match"):parse_shot(row)

    def test_demo_writes_are_rejected_and_personal_export_is_separate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"personal.csv";app=application(p)
            payload={"session":"2026-12-01","distance_m":12,"foot":"weak","on_target":1,"drill":"standard","x_m":0,"y_m":12}
            from localweb import ApiError
            with self.assertRaises(ApiError):app("POST","/api/shots",{"source":["demo"]},payload)
            self.assertFalse(p.exists())
            app("POST","/api/shots",{},payload)
            self.assertEqual(len(app("GET","/api/shots",{},None)["shots"]),1)
            self.assertFalse(app("GET","/api/shots",{},None)["simulated"])

if __name__=="__main__":unittest.main()
