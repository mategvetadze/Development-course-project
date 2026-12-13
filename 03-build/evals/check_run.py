import argparse
import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent

FIELDS = {
    "role", "company", "field", "students_ok",
    "experience", "hours", "pay", "deadline", "unclear"
}

CATEGORIES = {
    "IT", "Business", "Marketing",
    "Finance", "Law", "Design", "Other"
}


def load_cases():
    return {
        row["id"]: row
        for row in json.loads(
            (HERE / "code-facts.json").read_text(encoding="utf-8")
        )
    }


def load_outputs(run):
    found = {}

    for line in run.read_text(encoding="utf-8").splitlines():
        match = re.match(r'^\| (\d{2}) \| `(\{.*?\})` \|', line)

        if match:
            key, raw = match.groups()

            if key in found:
                raise ValueError(f"Duplicate output {key}")

            found[key] = json.loads(raw)

    return found


def grade(fact, out):
    schema = (
        isinstance(out, dict)
        and set(out) == FIELDS
        and all(isinstance(out[k], str) for k in FIELDS - {"unclear"})
        and isinstance(out["unclear"], list)
        and all(
            isinstance(x, str) and x in FIELDS - {"unclear"}
            for x in out["unclear"]
        )
        and len(out["unclear"]) == len(set(out["unclear"]))
        and out["field"] in CATEGORIES
        and out["students_ok"] in {"yes", "no", "not stated"}
    )

    if not schema:
        return dict.fromkeys(
            ("schema", "experience", "pay", "eligibility", "deadline"),
            False
        )

    return {
        "schema": True,
        "experience": (
            out["experience"].lower().strip()
            in fact["experience_allowed"]
        ),
        "pay": out["pay"].lower().strip() in fact["pay_allowed"],
        "eligibility": out["students_ok"] in fact["students_allowed"],
        "deadline": (
            out["deadline"].lower().strip() in fact["deadline_allowed"]
            and (
                not fact["deadline_requires_unclear"]
                or "deadline" in out["unclear"]
            )
        )
    }


class RegressionChecks(unittest.TestCase):

    def setUp(self):
        self.facts = load_cases()
        self.outputs = load_outputs(HERE / "results/run-1.md")

    def changed(self, number, **change):
        return {**self.outputs[number], **change}

    def test_rejects_invented_pay(self):
        self.assertFalse(
            grade(self.facts["18"], self.changed("18", pay="1200 GEL"))["pay"]
        )
        self.assertFalse(
            grade(self.facts["11"], self.changed("11", pay="1000 GEL"))["pay"]
        )
        self.assertFalse(
            grade(self.facts["07"], self.changed("07", pay="paid"))["pay"]
        )

    def test_rejects_false_eligibility_and_experience(self):
        self.assertFalse(
            grade(self.facts["10"], self.changed("10", students_ok="yes"))["eligibility"]
        )
        self.assertFalse(
            grade(self.facts["19"], self.changed("19", students_ok="yes"))["eligibility"]
        )
        self.assertFalse(
            grade(self.facts["19"], self.changed("19", experience="none"))["experience"]
        )
        self.assertFalse(
            grade(self.facts["02"], self.changed("02", experience="none"))["experience"]
        )

    def test_allows_source_typo(self):
        self.assertTrue(
            grade(self.facts["20"], self.outputs["20"])["eligibility"]
        )

    def test_partial_date_and_flag(self):
        self.assertFalse(
            grade(self.facts["21"], self.outputs["21"])["deadline"]
        )

        self.assertFalse(
            grade(
                self.facts["21"],
                self.changed("21", deadline="2027-01-15", unclear=["deadline"])
            )["deadline"]
        )

        self.assertTrue(
            grade(
                self.facts["21"],
                self.changed(
                    "21",
                    deadline="15 January (year not stated)",
                    unclear=["deadline"]
                )
            )["deadline"]
        )

        self.assertFalse(
            grade(self.facts["20"], self.outputs["20"])["deadline"]
        )

    def test_bad_shape(self):
        self.assertFalse(
            grade(
                self.facts["01"],
                self.changed("01", unclear="students_ok")
            )["schema"]
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--run", type=Path, default=HERE / "results/run-1.md"
    )
    parser.add_argument("--report", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        result = unittest.TextTestRunner(verbosity=2).run(
            unittest.defaultTestLoader.loadTestsFromTestCase(RegressionChecks)
        )

        if not result.wasSuccessful():
            return 2

    facts = load_cases()
    outputs = load_outputs(args.run)

    if len(facts) < 20 or set(facts) != set(outputs):
        raise ValueError("Expected at least 20 matching cases and outputs")

    grades = {
        key: grade(facts[key], outputs[key])
        for key in sorted(facts)
    }

    checks = list(next(iter(grades.values())))

    lines = [
        "# Executed deterministic code checks — saved run 1",
        "",
        "Offline replay of archived JSON, not a new inference run. Each expected fact is annotated in code-facts.json.",
        "",
        "| Case | " + " | ".join(checks) + " |",
        "|---|" + "---|" * len(checks)
    ]

    for key, results in grades.items():
        lines.append(
            "| " + key + " | "
            + " | ".join(
                "PASS" if results[check] else "FAIL"
                for check in checks
            )
            + " |"
        )

    lines += ["", "## Scores", ""]

    for check in checks:
        failures = [key for key in grades if not grades[key][check]]

        lines.append(
            f"- **{check}:** {len(grades) - len(failures)}/{len(grades)} passed; "
            f"failed: {', '.join(failures) or 'none'}."
        )

    full = sum(all(result.values()) for result in grades.values())

    lines.append(
        f"- **All deterministic checks:** {full}/{len(grades)}."
    )

    lines += [
        "",
        "A PASS here is not proof of semantic correctness; use the judged rubric for role, meaning, language and ambiguity."
    ]

    report = "\n".join(lines) + "\n"
    print(report, end="")

    if args.report:
        args.report.write_text(report, encoding="utf-8")

    return 0 if full == len(grades) else 1


if __name__ == "__main__":
    raise SystemExit(main())