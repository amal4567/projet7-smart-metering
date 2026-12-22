import unittest
from datetime import datetime

from comparison.report import compare


class TestComparison(unittest.TestCase):
    def setUp(self):
        self.day = datetime(2006, 12, 17)
        self.batch = [{"hour": str(self.day), "measurement_count": "60",
                       "average_power_kw": "1.8825", "maximum_power_kw": "5"}]
        self.stream = [{"window_start": str(self.day) + ".000",
                        "window_end": "2006-12-17 01:00:00",
                        "moyenne_kw": 1.88246666666, "maximum_kw": 5, "nombre_mesures": 60}]

    def result(self):
        return compare(self.batch, self.stream, self.day)[0]

    def test_rounding_and_inclusive_threshold(self):
        self.assertEqual(self.result()["statut"], "OK")
        self.assertTrue(self.result()["pic"])

    def test_missing(self):
        self.stream.clear()
        self.assertEqual(self.result()["statut"], "Flink absent")
        self.assertIsNone(self.result()["ecart_kw"])

    def test_duplicate(self):
        self.stream *= 2
        self.assertEqual(self.result()["statut"], "Doublon")

    def test_count(self):
        self.stream[0]["nombre_mesures"] = 59
        self.assertEqual(self.result()["statut"], "Effectif incorrect")

    def test_mean(self):
        self.stream[0]["moyenne_kw"] = 1.88256
        self.assertEqual(self.result()["statut"], "Écart")

    def test_invalid(self):
        self.stream[0]["moyenne_kw"] = float("nan")
        self.assertEqual(self.result()["statut"], "Valeur invalide")

    def test_wrong_window(self):
        self.stream[0]["window_end"] = "2006-12-17 00:05:00"
        with self.assertRaises(ValueError):
            self.result()

    def test_peak(self):
        self.stream[0]["maximum_kw"] = 4.99998
        self.assertEqual(self.result()["statut"], "Pic différent")
