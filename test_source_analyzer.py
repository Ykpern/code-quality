from source_analyzer import analyze
assert analyze('def good():\n    return 1\n') == []
issues = analyze('def bad(a,b,c,d,e,f):\n    try:\n        pass\n    except:\n        pass\n', 2)
assert {i['rule'] for i in issues} == {'long_function', 'too_many_arguments', 'bare_except'}
print('2 checks passed')
