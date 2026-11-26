"""Check all project .py files for syntax errors."""
import ast, os, sys

errors = []
ok = []
for root, dirs, files in os.walk('.'):
    dirs[:] = [d for d in dirs if d not in ['venv', '__pycache__', '.git']]
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f)
            try:
                with open(path, 'r', encoding='utf-8') as fh:
                    ast.parse(fh.read())
                ok.append(path)
            except SyntaxError as e:
                errors.append(f'{path}: line {e.lineno} – {e.msg}')

with open('syntax_check.log', 'w') as f:
    f.write(f"OK: {len(ok)} files\n")
    if errors:
        f.write(f"ERRORS: {len(errors)}\n")
        for e in errors:
            f.write(e + "\n")
    else:
        f.write("No syntax errors found.\n")

print(f"Checked {len(ok)+len(errors)} files. Errors: {len(errors)}")
for e in errors:
    print("SYNTAX ERROR:", e)
