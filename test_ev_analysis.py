import tempfile
import unittest
from pathlib import Path
import pandas as pd
from ev_analysis import FIELDS, load_data, summarize, evaluate_model_year, run


class TestEVAnalysis(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'sample.csv'
        self.rows = [['1', 'WA', 'King', 2020, ' Tesla ', 'MODEL 3', 'BEV', 0],
                     ['2', 'WA', 'King', 2020, 'TESLA', 'MODEL 3', 'BEV', 200],
                     ['3', 'WA', None, 2021, 'NISSAN', 'LEAF', 'BEV', 100]]

    def save(self, rows):
        pd.DataFrame(rows, columns=FIELDS).to_csv(self.path, index=False)

    def test_identity_and_unknown_range(self):
        self.save(self.rows + [self.rows[0]])
        df, audit = load_data(self.path)
        self.assertEqual(audit['unique_vehicles'], 3)
        self.assertEqual(audit['duplicate_rows_removed'], 1)
        self.assertEqual(audit['unknown_range'], 1)
        self.assertEqual(summarize(df)['makes']['TESLA'], 2)
        self.assertEqual(summarize(df)['counties'].sum(), 2)

    def test_conflicting_id_rejected(self):
        self.save(self.rows + [['1', 'WA', 'King', 2020, 'FORD', 'MACH-E', 'BEV', 100]])
        with self.assertRaises(ValueError):
            load_data(self.path)

    def test_invalid_year_rejected(self):
        self.save([['1', 'WA', 'King', 'bad', 'FORD', 'MACH-E', 'BEV', 100]])
        with self.assertRaises(ValueError):
            load_data(self.path)

    def test_range_threshold_and_type(self):
        rows = [[str(i), 'WA', 'King', 2020, 'TESLA', 'MODEL 3', 'BEV', 200] for i in range(5)]
        self.save(rows + [['6', 'WA', 'King', 2020, 'TESLA', 'MODEL 3', 'BEV', 0]])
        df, _ = load_data(self.path)
        result = summarize(df)['known_range_by_type_make'].loc[('BEV', 'TESLA')]
        self.assertEqual(result.known_count, 5)
        self.assertEqual(result.mean_miles, 200)

    def test_holdout_is_chronological(self):
        series = pd.Series([1, 2, 3, 4, 5, 6, 7, 8], index=range(2018, 2026))
        result, metrics = evaluate_model_year(series)
        self.assertEqual(result.model_year.tolist(), [2024, 2025])
        self.assertAlmostEqual(metrics['linear_mae'], 0)
        self.assertAlmostEqual(metrics['last_cohort_mae'], 1.5)

    def test_end_to_end(self):
        self.save([[str(i), 'WA', 'King', 2018+i, 'TESLA', 'MODEL 3', 'BEV', 200] for i in range(8)])
        out = Path(self.tmp.name) / 'reports'
        run(self.path, out)
        self.assertTrue((out / 'summary.json').is_file())
        self.assertTrue((out / 'model_year.png').is_file())
        self.assertTrue((out / 'holdout.csv').is_file())


if __name__ == '__main__':
    unittest.main()
