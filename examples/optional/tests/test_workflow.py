from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from qa_workflow.exports import ExportService, reconcile, verify
from qa_workflow.report import report
from qa_workflow.review import triage
from qa_workflow.speech import compare, distance, normalize
from run import BASE, read, run

EXAMPLES = BASE / "examples"


class SpeechTests(unittest.TestCase):
    def setUp(self):
        self.samples = read(EXAMPLES / "speech.json")

    def test_insert_delete_replace_and_empty(self):
        for left, right, edits in [("甲", "甲乙", 1), ("甲乙", "甲", 1), ("甲", "乙", 1),
                                   ("甲乙", "", 2), ("甲乙丙", "甲乙丙", 0)]:
            with self.subTest(left=left, right=right):
                self.assertEqual(distance(left, right), edits)

    def test_normalization(self):
        self.assertEqual(normalize("ＡＢＣ 你好！"), "abc你好")

    def test_weighted_rate_not_average_of_samples(self):
        result = compare(self.samples)
        self.assertAlmostEqual(result["full"]["cer"], 9 / 39)
        self.assertAlmostEqual(result["filtered"]["cer"], 3 / 33)
        self.assertEqual(result["groups"]["大厅"]["empty"], 1)

    def test_no_comparison_if_all_empty(self):
        self.assertIsNone(compare([self.samples[3]])["gap_pp"])

    def test_invalid_samples(self):
        row = self.samples[0]
        for invalid in [[], [row, row], [dict(row, reference=" ... ")], [dict(row, transcript=None)]]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                compare(invalid)

    def test_many_insertions_can_exceed_one(self):
        result = compare([dict(self.samples[0], reference="甲", transcript="甲乙丙")])
        self.assertEqual(result["full"]["cer"], 2)

    def test_escape_sample_text(self):
        injected = dict(self.samples[0], transcript="<script>alert(1)</script>")
        self.assertNotIn("<script>", report({"speech": compare([injected])}))


class ExportTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.database = Path(temp.name) / "tasks.sqlite"
        self.service = ExportService(self.database)
        self.orders = read(EXAMPLES / "orders.json")

    def test_resume_after_visibility_delay(self):
        task = self.service.submit("one", self.orders, "normal")
        initial = verify(self.service, task, self.orders, 2)
        self.assertEqual(initial["verdict"], "未验证")
        self.assertEqual(initial["history"], ["RUNNING", "WAIT_FOR_VIEW"])
        new_service = ExportService(self.database)
        result = verify(new_service, task, self.orders, 1)
        self.assertEqual(result["verdict"], "通过")
        self.assertEqual(result["task"], task)

    def test_same_batch_concurrently_creates_one_task(self):
        def submit(_):
            return self.service.submit("shared", self.orders, "normal")

        with ThreadPoolExecutor(max_workers=5) as pool:
            self.assertEqual(len(set(pool.map(submit, range(10)))), 1)

    def test_changed_inputs_cannot_reuse_batch(self):
        self.service.submit("one", self.orders, "normal")
        with self.assertRaises(ValueError):
            self.service.submit("one", self.orders[:-1], "normal")

    def test_bad_output_and_service_failure(self):
        for variant in ["duplicate", "missing", "failed"]:
            task = self.service.submit(variant, self.orders, variant)
            result = verify(self.service, task, self.orders, 3)
            self.assertEqual(result["verdict"], "失败")

    def test_equal_amount_does_not_mask_wrong_rows(self):
        output = {"csv": "id,amount_cents\nother,5000\n", "total_cents": 5000}
        self.assertEqual(reconcile(self.orders, output)["verdict"], "失败")

    def test_bad_csv(self):
        output = {"csv": "id,amount_cents\nX,nan\n", "total_cents": 5000}
        self.assertEqual(reconcile(self.orders, output)["verdict"], "失败")

    def test_unknown_task(self):
        with self.assertRaises(KeyError):
            self.service.poll(999)


class WorkflowTests(unittest.TestCase):
    def test_invalid_reviewers(self):
        bundle = read(EXAMPLES / "reviews.json")
        votes = bundle["reviews"]["R1"]
        votes["A1"] = votes.pop("B1")
        with self.assertRaises(ValueError):
            triage(bundle)

    def test_missing_case(self):
        bundle = read(EXAMPLES / "reviews.json")
        del bundle["cases"]["R1"]
        with self.assertRaises(ValueError):
            triage(bundle)

    def test_end_to_end(self):
        with TemporaryDirectory() as root:
            result = run("all", EXAMPLES, Path(root))
            risks = {r["risk"]: r for r in result["risks"]}
            self.assertEqual(len(risks["R1"]["findings"]), 2)
            self.assertEqual((risks["R1"]["status"], risks["R1"]["retest"]), ("失败", "通过"))
            self.assertEqual(risks["R2"]["status"], "保留意见")
            self.assertEqual(risks["R3"]["status"], "通过")
            self.assertEqual(risks["R4"]["status"], "未验证")
            self.assertEqual(result["export"]["before"]["extra"], [("BK-01", 1890)])
            self.assertIn("未验证", (Path(root) / "report.html").read_text(encoding="utf-8"))
            self.assertEqual(read(Path(root) / "evidence.json")["export"]["after"]["actual_cents"], 5000)


if __name__ == "__main__":
    unittest.main()
