"""Show how to pass paths and retained outputs using plain text markers."""

import shlex
import tomllib
from pathlib import Path

from gwflow import Task, Workflow, shell, task_template

from gwflow_genomics import BamSample, CramSample


@task_template
def write_markers():
    task = Task(inputs=[])
    write = task.target("write", inputs=[], outputs=["bam.txt", "bai.txt"])
    write << "echo BAM > bam.txt && echo BAI > bai.txt"
    for name in ("bam", "bai"):
        task.retain(name, source=write.output(f"{name}.txt"), path=f"{name}.txt")
    return task


@task_template
def summarize(original: CramSample, derived: BamSample):
    task = Task(inputs=[original.cram, original.crai, derived.bam, derived.bai])
    read = task.target("read", inputs=task.inputs, outputs=["summary.txt"])
    read << shell(
        f"printf '%s\\n' {shlex.quote(original.sample_name)} > summary.txt && "
        "cat {cram} {crai} {bam} {bai} >> summary.txt",
        cram=original.cram,
        crai=original.crai,
        bam=derived.bam,
        bai=derived.bai,
    )
    task.retain("summary", source=read.output("summary.txt"), path="summary.txt")
    return task


profile = tomllib.loads(Path(__file__).with_name("profile.toml").read_text())
gwf = Workflow(defaults={"cores": 1, "memory": "1g", "walltime": "00:10:00"})
original = CramSample(sample_name=profile["sample_name"], cram=Path("cram.txt"), crai="crai.txt")
markers = gwf.task(write_markers(), alias="markers")
derived = BamSample(
    sample_name=original.sample_name,
    bam=markers.outputs["bam"],
    bai=markers.outputs["bai"],
)
gwf.task(summarize(original, derived), alias="summary", key="example", result_dir="summary")
