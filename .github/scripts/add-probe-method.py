"""Experiment helper: add one method to a Java class, before its last closing brace.

Used by the PIT history experiment to change the bytecode of exactly one class.
"""
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as handle:
    text = handle.read()
cut = text.rindex("}")
probe = (
    "\n\tstatic int pitHistoryProbe(int value)\n"
    "\t{\n"
    "\t\treturn value + 1;\n"
    "\t}\n"
)
with open(path, "w", encoding="utf-8") as handle:
    handle.write(text[:cut] + probe + text[cut:])
print("added pitHistoryProbe to", path)
