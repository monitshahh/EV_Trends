"""Regression checks for the unchanged bundled CSV; run from the repository."""
import unittest
from ev_analysis import DATA, load_data, summarize, evaluate_model_year


class TestBundledSnapshot(unittest.TestCase):
    def test_snapshot(self):
        df, audit = load_data(DATA)
        self.assertEqual(audit['input_rows'], 999)
        self.assertEqual(audit['unique_vehicles'], 999)
        self.assertEqual(audit['known_range'], 583)
        self.assertEqual(audit['unknown_range'], 416)
        tables = summarize(df)
        self.assertEqual(tables['types']['Battery Electric Vehicle (BEV)'], 744)
        self.assertEqual(tables['types']['Plug-in Hybrid Electric Vehicle (PHEV)'], 255)
        self.assertEqual(tables['makes']['TESLA'], 393)
        self.assertEqual(tables['counties'].loc[('WA', 'King')], 500)
        self.assertEqual(tables['years'].sum(), 999)
        _, metrics = evaluate_model_year(tables['years'])
        self.assertAlmostEqual(metrics['linear_mae'], 47.727272727273, places=6)
        self.assertAlmostEqual(metrics['last_cohort_mae'], 48.0, places=6)


if __name__ == '__main__':
    unittest.main()
