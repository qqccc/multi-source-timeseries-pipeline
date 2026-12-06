"""One behavior, one test: a completed stage is skipped on rerun."""
import shutil
import unittest
from pathlib import Path

from pipeline import CheckpointStore, Stage, run_pipeline


class FakeStage(Stage):
    name = "fake"
    params = {"p": 1}
    calls = 0

    def run(self, ctx):
        FakeStage.calls += 1
        return {"total_in": 1, "pass": 1, "fail": 0}


class TestCheckpointSkip(unittest.TestCase):
    def test_rerun_skips_completed_stage(self):
        # scratch dir under outputs/ (gitignored); tempfile.mkdtemp is
        # avoided because its 0700 perms are blocked by some sandboxes
        td = Path(__file__).resolve().parent.parent / "outputs" / "_test_checkpoint_skip"
        shutil.rmtree(td, ignore_errors=True)
        try:
            store = CheckpointStore(td)
            run_pipeline([FakeStage()], {"artifacts": {}}, store)
            self.assertEqual(FakeStage.calls, 1)
            arts = run_pipeline([FakeStage()], {"artifacts": {}}, store)
            self.assertEqual(FakeStage.calls, 1)  # not re-run
            self.assertTrue(arts["fake"]["skipped"])
        finally:
            shutil.rmtree(td, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
