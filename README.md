# gwflow-genomics

Use `CramSample` and `BamSample` to pass one sample name, alignment, and
index together. Both are immutable Python dataclasses. A caller assigns
roles such as tumor and normal separately.

## Use paths or named Task outputs

Supply both files explicitly. The index can be in a different directory
from the alignment.

```python
from pathlib import Path

from gwflow_genomics import BamSample, CramSample

original = CramSample(
    sample_name="Case-01",
    cram=Path("data/case.cram"),
    crai="indexes/case.crai",
)
```

If `upstream` is a Task handle with retained outputs named `bam` and `bai`,
pass those references directly.

```python
derived = BamSample(
    sample_name=original.sample_name,
    bam=upstream.outputs["bam"],
    bai=upstream.outputs["bai"],
)
```

Both classes preserve paths and output references as supplied. They do
not open files, infer indexes, or require outputs to exist yet. A consuming
Task declares both files as inputs.

## Sample names

Both constructors require a string matching `[A-Za-z0-9][A-Za-z0-9._-]*`
in full. They preserve case and spelling. For example, `Case-01` is valid
and `Case/01` raises `ValueError` immediately. The classes impose no length
limit. Tool packages check their generated filenames, alignment headers,
and any requirements for distinct sample names.

## Run the example

The [example Workflow](example/workflow.py) uses four plain text markers to
show how paths and retained outputs reach a downstream Task. It needs no
alignment data or container. With the package installed, start local workers
from `example/` in one terminal.

```bash
gwflow -b local workers -n 2 --max-memory 4g
```

In another terminal, run the following commands from the same directory.

```bash
gwflow -b local run
gwflow -b local wait
cat results/summary/summary.txt
```

The summary contains the name from [profile.toml](example/profile.toml)
followed by `CRAM`, `CRAI`, `BAM`, and `BAI` on separate lines.

## Test a checkout

Use x86-64 Linux, Python 3.12, and Conda. From the repository root, build
a local package and test it in a fresh environment.

```bash
conda env create -f environment.yml
conda activate gwflow-genomics-dev
scratch=$(mktemp -d)
bash scripts/build-package.sh "$scratch/package"
bash scripts/validate-package.sh "$scratch"/package/*.conda \
  "$scratch/test" 1.1.0
```

For fast checks in the development environment, run
`PYTHONPATH=src python -m unittest discover -s tests/unit -v`.
CI also checks cleanup, reuse, and recomputation after a sample name change.
See the [release guide](docs/releasing.md) for publication checks.
