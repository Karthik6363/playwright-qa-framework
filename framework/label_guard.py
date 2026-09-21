"""Two-way field-label guard.

Most label checks only notice a field that disappeared. That misses the more
dangerous change: a field quietly *added* to a form, shipped without anyone
agreeing what it does or validating it.

This compares the expected field set against what the page actually renders,
in both directions, and reports three categories separately:

    missing  - expected, not rendered        (a field or its label vanished)
    added    - rendered, never expected      (silently introduced)
    renamed  - present, but the label changed
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class LabelDiff:
    missing: dict[str, str] = field(default_factory=dict)
    added: list[str] = field(default_factory=list)
    renamed: dict[str, tuple[str, str]] = field(default_factory=dict)

    @property
    def clean(self) -> bool:
        return not (self.missing or self.added or self.renamed)

    def report(self) -> str:
        if self.clean:
            return "labels match the specification in both directions"
        lines: list[str] = []
        for name, expected in self.missing.items():
            lines.append(f"MISSING  {name}: expected label '{expected}', field not rendered")
        for name in self.added:
            lines.append(f"ADDED    {name}: rendered but absent from the specification")
        for name, (expected, actual) in self.renamed.items():
            lines.append(f"RENAMED  {name}: expected '{expected}', found '{actual}'")
        return "\n".join(lines)


def compare(expected: dict[str, str], actual: dict[str, str]) -> LabelDiff:
    """expected/actual map field name -> visible label text."""
    diff = LabelDiff()
    for name, want in expected.items():
        if name not in actual or not actual[name]:
            diff.missing[name] = want
        elif actual[name] != want:
            diff.renamed[name] = (want, actual[name])
    diff.added = [n for n in actual if n not in expected]
    return diff
