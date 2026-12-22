import unittest
import personal_expense_analyzer as app


class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = app.load_data(app.DATA_FILE)

    def test_cleaning(self):
        self.assertEqual(self.df.shape, (2906, 7))
        self.assertFalse(self.df.duplicated().any())
        self.assertTrue(self.df.amount.gt(0).all())
        self.assertEqual(self.df.month.nunique(), 36)

    def test_totals(self):
        totals = app.category_analysis(self.df, charts=False)
        self.assertEqual(totals.total_Rs.sum(), 1432056)
        monthly = self.df.groupby("month").amount.sum()
        self.assertEqual(monthly.gt(app.MONTHLY_INCOME).sum(), 5)
        trend = app.monthly_trend(self.df, charts=False)
        self.assertEqual(trend.MA3.iloc[-1], round(monthly.tail(3).mean()))

    def test_budget_and_habits(self):
        table = app.budget_analysis(self.df, charts=False)
        self.assertEqual(table.status.eq("Over").sum(), 5)
        self.assertEqual(table.loc["Shopping", "difference"], 744)
        days, modes = app.habit_analysis(self.df, charts=False)
        self.assertEqual(list(days.index), app.DAY_ORDER)
        self.assertAlmostEqual(modes.sum(), 100, delta=.3)

    def test_outliers_and_seasons(self):
        top = app.anomaly_analysis(self.df, charts=False)
        self.assertEqual(top.amount.iloc[0], 52000)
        self.assertTrue(top.z_score.gt(3).all())
        self.assertEqual(app.seasonal_heatmap(self.df, charts=False).shape, (11, 12))

