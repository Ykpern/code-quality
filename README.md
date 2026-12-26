# Python Code Quality Analyzer

[![Tests](https://github.com/Ykpern/code-quality/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/code-quality/actions/workflows/tests.yml)

Quality gates are most valuable when a failure can be traced back to the rule and the exact source file. This tool reviews miniature Python modules and produces evidence rather than a single opaque score.

## How it works

The source analyzer parses Python into an AST and walks functions and handlers for configured rule findings. The quality gate aggregates rule violations and syntax errors against a budget. The complexity graph adds branch-count, function length, return and call inventory; its complexity estimate is intentionally narrower than a complete control-flow graph.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/code-quality.git
cd code-quality
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Inspect the analyzer itself using the independent source-file CLI.

```sh
python source_analyzer.py source_analyzer.py --max-lines 25
```

## Input and sample results

`sources` maps filenames to Python source; `max_lines` and `budget` configure the demonstration checks.

| Field | Shape in the fixture |
| --- | --- |
| `sources` | object (3 keys) |
| `max_lines` | integer |
| `budget` | integer |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `passed` | Sample quality gate result | `false` |
| `syntax_errors` | Invalid source files | `[{"file": "bad.py", "line": 1, "message": "'(' was never closed"}]` |
| `engineering_analysis.functions` | Function-level complexity records | 2 items; first: `{"file": "a.py", "function": "f", "cyclomatic": 2, "returns": 0, "loc": 5, "calls": []}` |

The `engineering_analysis` section comes from `complexity_graph.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a small function with nested decisions plus a syntax error; inspect the difference between syntax failures and complexity findings.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`source_analyzer.py`](source_analyzer.py) | Parse AST and apply rules. |
| [`quality_gate.py`](quality_gate.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`complexity_graph.py`](complexity_graph.py) | Measure function complexity. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Clean function, long function, excessive arguments and bare exception rules.

The scenario and `complexity_graph.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_complexity_graph.py`](test_complexity_graph.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(len(report['syntax_errors']), 1)
self.assertEqual(len(report['functions']), 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_source_analyzer.py
python test_quality_gate.py
python test_server.py
python test_complexity_graph.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The analyzer does not execute source, resolve types, build a full control-flow graph or replace established lint tools.

A natural next step would be to add configurable rule sets, project-wide reports and more precise complexity handling.
