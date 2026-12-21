import unittest
from score_clusters import score_payload


def pool(n=5):
    return dict(marketplace="US", data_month="2026-11", recent_window_days=90,
                items=[dict(cluster_id="A", asin=str(i), source_id=str(i+1),
                            same_form=True, units=120, available_days=90)
                       for i in range(n)])


def result(data):
    return score_payload(data)["clusters"][0]


class ClusterTests(unittest.TestCase):
    def test_control(self):
        self.assertEqual(result(pool())["新品簇判定"], "强新品簇")

    def test_old(self):
        data = pool()
        for item in data["items"]:
            item["available_days"] = 365
        self.assertEqual(result(data)["新品簇样本数"], 0)
        self.assertIsNone(result(data)["簇内月销量合计"])

    def test_unknown(self):
        for val in (None, "", "-", -1, "nan", "inf"):
            data = pool()
            for item in data["items"]:
                item["units"] = val
            for k in ("簇内月销量合计", "新品簇达标率", "已知月销量小计"):
                self.assertIsNone(result(data)[k])
        data = pool()
        data["items"][0]["units"] = None
        self.assertEqual(result(data)["已知月销量小计"], 480)
        self.assertEqual(result(data)["新品簇判定"], "待验证")

    def test_sources_and_shape(self):
        for key, value in (("source_id", "same"), ("same_form", None), ("available_days", -1)):
            data = pool()
            for item in data["items"]:
                item[key] = value
            self.assertEqual(result(data)["新品簇判定"], "待验证")

    def test_context(self):
        for key in ("marketplace", "data_month"):
            data = pool()
            data["items"][0][key] = "other"
            with self.assertRaises(ValueError):
                result(data)

    def test_niche(self):
        data = pool(3)
        data["min_sample"] = 3
        self.assertEqual(result(data)["新品簇判定"], "待验证")
        data["niche"] = True
        self.assertEqual(result(data)["新品簇判定"], "强新品簇")

    def test_duplicate_and_variant(self):
        data = pool()
        data["items"] += [data["items"][0].copy(), dict(data["items"][0], asin="v", is_variant=True)]
        self.assertEqual(result(data)["簇内月销量合计"], 600)
