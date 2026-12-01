"""History experiment: make the one change of a scenario in the working tree.

Usage: history-scenario.py <scenario>
Every scenario starts from the restored sources and changes exactly one thing.
Lives only on the branch experiment/history-blind-spots.
"""
import os
import re
import sys

TEST = "src/test/java/io/github/astrapi69/collection/"


def rewrite(path, change):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    changed = change(text)
    if changed == text:
        sys.exit("%s: the change did not apply" % path)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(changed)
    print("changed", path)


def control():
    print("nothing changed")


def timeout_test_deleted():
    # one of the three TIMED_OUT mutants of the project is in SetEnumeration.hasMoreElements
    os.remove(TEST + "enumeration/SetEnumerationTest.java")
    print("deleted", TEST + "enumeration/SetEnumerationTest.java")


def test_class_deleted():
    os.remove(TEST + "list/VectorExtensionsTest.java")
    print("deleted", TEST + "list/VectorExtensionsTest.java")


def test_weakened_directly():
    # the test still runs every step, it no longer compares what the steps give
    old = "\t\tassertEquals(Elements.list(results), IteratorSteps.run(iterator, steps));\n"
    new = "\t\tIteratorSteps.run(iterator, steps);\n"

    def change(text):
        if text.count(old) != 1:
            sys.exit("expected exactly one assertion to weaken, found %d" % text.count(old))
        return text.replace(old, new)
    rewrite(TEST + "iterator/EnumerationIteratorTest.java", change)


def test_weakened_through_helper():
    # every assertion method of the helper returns at once; the three test classes that call
    # it (UniqueListTest, SortedListTest, SortedUniqueListTest) stay byte-identical
    pattern = re.compile(r"(\tstatic void assert\w+\(Function<Collection<String>, List<String>> newList\)\n\t\{\n)")

    def change(text):
        found = pattern.findall(text)
        if len(found) != 4:
            sys.exit("expected 4 assertion methods, found %d" % len(found))
        return pattern.sub(r"\1\t\tif (newList != null)\n\t\t{\n\t\t\treturn;\n\t\t}\n", text)
    rewrite(TEST + "list/SubListViewAssertions.java", change)


SCENARIOS = {
    "control": control,
    "timeout-test-deleted": timeout_test_deleted,
    "test-class-deleted": test_class_deleted,
    "test-weakened-directly": test_weakened_directly,
    "test-weakened-through-helper": test_weakened_through_helper,
}

if len(sys.argv) != 2 or sys.argv[1] not in SCENARIOS:
    sys.exit("usage: history-scenario.py <%s>" % "|".join(SCENARIOS))
SCENARIOS[sys.argv[1]]()
