"""Compare two PIT XML reports: the same mutants with the same status in both?

Usage: compare-mutations.py <first mutations.xml> <second mutations.xml>
A mutant is identified by class, method, line, mutator and description.
Exits with 1 when the reports differ.
"""
import sys
import xml.etree.ElementTree as ET
from collections import Counter


def load(path):
    mutants = {}
    for m in ET.parse(path).getroot().findall("mutation"):
        key = (m.findtext("mutatedClass"), m.findtext("mutatedMethod"), m.findtext("lineNumber"),
               m.findtext("mutator").rsplit(".", 1)[-1], m.findtext("description"))
        mutants[key] = m.get("status")
    return mutants


first, second = load(sys.argv[1]), load(sys.argv[2])
for name, mutants in ((sys.argv[1], first), (sys.argv[2], second)):
    print("%s: %d mutants, %s" % (name, len(mutants), dict(sorted(Counter(mutants.values()).items()))))

only_first = sorted(set(first) - set(second))
only_second = sorted(set(second) - set(first))
different = sorted(k for k in set(first) & set(second) if first[k] != second[k])
for label, keys in (("only in the first", only_first), ("only in the second", only_second),
                    ("different status", different)):
    for key in keys:
        print("%s: %s" % (label, " | ".join(key)))

if only_first or only_second or different:
    sys.exit(1)
print("both reports hold the same mutants with the same status")
