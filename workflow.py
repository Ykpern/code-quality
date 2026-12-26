"""Analyze a multi-file codebase, collect syntax failures, aggregate rule counts, and enforce a configurable finding budget."""
from collections import Counter
from app import analyze

def run(data):
    files = []
    counts = Counter()
    errors = []
    for name, source in sorted(data['sources'].items()):
        try:
            issues = analyze(source, data.get('max_lines', 40))
        except SyntaxError as exc:
            errors.append({'file': name, 'line': exc.lineno, 'message': exc.msg})
            continue
        counts.update((i['rule'] for i in issues))
        files.append({'name': name, 'lines': len(source.splitlines()), 'issues': issues})
    findings = sum(counts.values())
    return {'files': files, 'findings': findings, 'rules': dict(counts), 'syntax_errors': errors, 'passed': not errors and findings <= data.get('budget', 0)}
