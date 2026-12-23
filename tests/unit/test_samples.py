import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from gwflow import Task, Workflow, task_template

from gwflow_genomics import BamSample, CramSample


@task_template
def upstream():
    task = Task(inputs=[])
    for key in ("cram", "crai", "bam", "bai"):
        write = task.target(key, inputs=[], outputs=["marker"])
        write << "touch marker"
        task.retain(key, source=write.output("marker"), path=key)
    return task


class SampleTests(unittest.TestCase):
    def test_explicit_paths_are_preserved_without_opening_files(self):
        alignment = Path("future files/alignment")
        index = "elsewhere/custom index"
        cram = CramSample(sample_name="Case-01", cram=alignment, crai=index)
        bam = BamSample(sample_name="Case-01", bam=alignment, bai=index)
        self.assertIs(cram.cram, alignment)
        self.assertIs(cram.crai, index)
        self.assertIs(bam.bam, alignment)
        self.assertIs(bam.bai, index)

    def test_named_outputs_keep_their_workflow_identity(self):
        with tempfile.TemporaryDirectory() as work:
            workflow = Workflow(working_dir=work)
            outputs = workflow.task(upstream()).outputs
            cram = CramSample(sample_name="A", cram=outputs["cram"], crai=outputs["crai"])
            bam = BamSample(sample_name="A", bam=outputs["bam"], bai=outputs["bai"])
            self.assertIs(cram.cram, outputs["cram"])
            self.assertIs(cram.crai, outputs["crai"])
            self.assertIs(bam.bam, outputs["bam"])
            self.assertIs(bam.bai, outputs["bai"])

    def test_alignment_and_index_are_required(self):
        for cls, alignment, index in ((CramSample, "cram", "crai"), (BamSample, "bam", "bai")):
            for field in (alignment, index):
                with self.subTest(cls=cls, missing=field), self.assertRaises(TypeError):
                    other = index if field == alignment else alignment
                    cls(sample_name="A", **{other: "file"})

    def test_valid_names_are_preserved_and_cannot_be_reassigned(self):
        for cls in (CramSample, BamSample):
            for name in ("A", "0", "Case-01", "9_a.B-2", "normal", "tumour", "A" * 1000):
                with self.subTest(cls=cls, name=name):
                    sample = cls(name, "alignment", "index")
                    self.assertEqual(sample.sample_name, name)
                    with self.assertRaises(FrozenInstanceError):
                        sample.sample_name = "changed"

    def test_invalid_names_fail_at_construction(self):
        for cls in (CramSample, BamSample):
            for name in ("", ".", "..", ".A", "-A", "_A", " A", "A ", "A B", "A\n",
                         "Case/01", "A\\B", "A:B", "A+", "é", "Aø", "１", 1, None, b"A"):
                with self.subTest(cls=cls, name=name), self.assertRaisesRegex(ValueError, "sample_name"):
                    cls(name, "alignment", "index")
