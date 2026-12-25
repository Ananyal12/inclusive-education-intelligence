import unittest
from analytics import load_data, make_database, attendance_gaps, ranked_comparisons, peer_summary
from research import load_notes, retrieve, ResearchIndex, attendance_notes

class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.frames = load_data()
        self.engine = make_database(self.frames, url="sqlite://")

    def tearDown(self):
        self.engine.dispose()

    def test_coverage(self):
        self.assertEqual(self.frames["attendance"].country.nunique(), 9)
        self.assertEqual(len(self.frames["attendance"]), 36)
        self.assertEqual(len(self.frames["functioning"]), 90)
        self.assertEqual(len(self.frames["equity"]), 80)

    def test_gap_calculation(self):
        gaps = attendance_gaps(self.engine)
        self.assertEqual(len(gaps), 18)
        row = gaps[(gaps.country == "Ghana") & (gaps.level == "Lower secondary")].iloc[0]
        self.assertEqual(row.gap_pp, 8)
        row = gaps[(gaps.country == "Guinea-Bissau") & (gaps.level == "Lower secondary")].iloc[0]
        self.assertEqual(row.gap_pp, -1)

    def test_retrieval(self):
        notes = load_notes()
        results = retrieve("Down syndrome heart hearing health", notes)
        self.assertEqual(results[0][0]["title"], "Down syndrome and health needs")
        self.assertEqual(retrieve("", notes), [])
        self.assertEqual(retrieve("xyzzy", notes), [])

    def test_rank_and_context(self):
        ranked = ranked_comparisons(self.engine)
        self.assertEqual(len(ranked), 18)
        secondary = ranked[ranked.level == "Lower secondary"]
        self.assertEqual(secondary.iloc[0].country, "Sao Tome and Principe")
        self.assertEqual(secondary.iloc[0].gap_rank, 1)
        self.assertAlmostEqual(peer_summary(secondary)["mean"], 71 / 9)
        self.assertTrue(secondary.gdp_per_capita_usd.notna().all())
        self.assertTrue(secondary.education_spending_pct_gdp.isna().any())

    def test_fact_retrieval(self):
        ranked = ranked_comparisons(self.engine)
        index = ResearchIndex(load_notes() + attendance_notes(ranked))
        result = index.search("Ghana lower secondary attendance gap")
        self.assertEqual(result[0][0]["title"], "Ghana Lower secondary attendance gap")

if __name__ == "__main__":
    unittest.main()
