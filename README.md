# Python Code Quality Analyzer

Quality gates are most valuable when a failure can be traced back to the rule and the exact source file. This tool reviews miniature Python modules and produces evidence rather than a single opaque score.

[![Tests](https://github.com/Ykpern/code-quality/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/code-quality/actions/workflows/tests.yml)

## A gate failure you can trace

The sample pairs a long function with a bare exception handler, a short valid function, and an incomplete definition. A budget of zero makes the gate fail. The syntax error in `bad.py` is reported distinctly from function-level findings.

| Evidence in report | Observed value |
| --- | --- |
| Sample quality gate result (`passed`) | `false` |
| Invalid source files (`syntax_errors`) | `[{"file": "bad.py", "line": 1, "message": "'(' was never closed"}]` |
| Function-level complexity records (`engineering_analysis.functions`) | 2 items; first: `{"file": "a.py", "function": "f", "cyclomatic": 2, "returns": 0, "loc": 5, "calls": []}` |

`sources` maps filenames to Python source; `max_lines` and `budget` configure the demonstration checks.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "sources": {
    "a.py": "def f(a,b,c,d,e,f):\n    try:\n        pass\n    except:\n        pass",
    "b.py": "def good():\n    return 1",
    "bad.py": "def broken("
  },
  "max_lines": 3,
  "budget": 0
}
```

## Syntax versus structural complexity

The source analyzer parses Python into an AST and walks functions and handlers for configured rule findings. The quality gate aggregates rule violations and syntax errors against a budget. The complexity graph adds branch-count, function length, return and call inventory; its complexity estimate is intentionally narrower than a complete control-flow graph.

An AST rule can identify a construct without running it. A file that cannot be parsed does not have a trustworthy function-complexity measurement; keep that error separate rather than assigning a misleading score.

### Source review and complexity measurements

The complexity pass examines parsed AST nodes; syntax errors are recorded separately from function-level findings.

```mermaid
flowchart TD
    A["Source map"] --> B{"Next source file?"}
    B -->|Yes| C["Parse Python AST"]
    C --> D{"Valid syntax?"}
    D -->|No| E["Record file and syntax-error line"]
    E --> B
    D -->|Yes| F["Walk function definitions"]
    F --> G["Count branch nodes and Boolean alternatives"]
    F --> H["Count returns, lines and direct calls"]
    G --> I["Build function metric record"]
    H --> I
    I --> B
    B -->|No| J["Rank functions by complexity and length"]
    J --> K["Count over-budget functions"]
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`source_analyzer.py`](source_analyzer.py) | Parse AST and apply rules | `analyze` |
| [`quality_gate.py`](quality_gate.py) | Quality gate findings (scenario orchestration) | `base_run`, `run` |
| [`complexity_graph.py`](complexity_graph.py) | Measure function complexity | `function_metrics`, `analyze` |

## Boundaries of the checks

The analyzer does not execute source, resolve types, build a full control-flow graph or replace established lint tools.

Further work: Add configurable rule sets, project-wide reports and more precise complexity handling.

## Reproduce this review

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/code-quality.git
cd code-quality
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Inspect the analyzer itself using the independent source-file CLI.

```sh
python source_analyzer.py source_analyzer.py --max-lines 25
```

## Verification and regression cases

[`test_complexity_graph.py`](test_complexity_graph.py) checks the sample invariants, including:

```python
self.assertEqual(len(report['syntax_errors']), 1)
self.assertEqual(len(report['functions']), 2)
```

Core checks: Clean function, long function, excessive arguments and bare exception rules.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_source_analyzer.py
python test_quality_gate.py
python test_server.py
python test_complexity_graph.py
python test_client.py
python test_batch_runner.py
```

## Change a validation case

Add a small function with nested decisions plus a syntax error; inspect the difference between syntax failures and complexity findings.

<details>
<summary>Inspect a scenario locally — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
