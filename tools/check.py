"""Check a setting against the English SRD: python tools/check.py post_apocalyptic

Problems (exit code 1): broken structure, a changed locked field, a name that differs from the
glossary, a name collision, changed numbers or locked terms, an old name left in a text.
Warnings: a changed count of words that carry rules ("can't", "unless", "until"...), a long text, or
changed numbers and terms in a text that holds no rules (FLAVOR).
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "source/2024/en"
NUMBER_WORDS = "one two three four five six seven eight nine ten once twice half double doubled halved".split()
RULE_WORDS = ("can't cannot don't doesn't isn't aren't mustn't not no never unless until only each any every "
              "first instead also minimum maximum before after if or and").split()

# Texts without rules: (file, field of the record).
FLAVOR = {("Subclasses", "summary"), ("Subclasses", "description"), ("Magic-Schools", "description")}


# Mistakes in the English source that a setting corrects: {text: corrected}.
SOURCE_ERRORS = {
    " Lamp (5 SP)": "",  # the end of the Ladder text belongs to the next item
    "11/2 pints": "1 1/2 pints",
    "Fiendwhich": "Fiend-which",
    "10-footby-20": "10-foot-by-20",
}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def words(items):
    """A pattern for whole names, the longest first."""
    items = sorted(set(items), key=len, reverse=True)
    return re.compile(r"(?<![\w'])(?:" + "|".join(map(re.escape, items)) + r")(?!\w)" if items else r"(?!)")


def plain(text):
    return re.sub(r"\s+", " ", text.replace("\u2019", "'"))


def is_link(value):
    return isinstance(value, dict) and "index" in value and "url" in value


class Check:
    def __init__(self, key, lang="en"):
        self.dir = ROOT / "2024" / key
        self.files = sorted((self.dir / lang).glob("5e-SRD-*.json"))
        self.locked = load(ROOT / "locked-terms.json")
        self.glossary = load(self.dir / "glossary.json")
        self.problems, self.warnings = [], []

        old_names, stays = set(), set()
        for path in SOURCE.glob("5e-SRD-*.json"):
            for row in load(path):
                (old_names if self.key(row) in self.glossary else stays).add(plain(row["name"]))
        unrecorded = set(self.locked["names_without_record"])
        # Texts also use the second half of a name alone ("Giant Ancestry: Fire's Burn").
        with_halves = lambda names: {h for n in names for h in (n, n.split(": ")[-1])}
        # Celestial is a language with a new name and a creature type that never changes: check it as a term.
        fixed = {t for group, items in self.locked.items() if group not in ("files", "fields", "name_prefixes") for t in items}
        self.old = words(with_halves(old_names) - fixed)
        self.new = words(with_halves(self.glossary.values()))
        # A record that keeps its name may contain an old name ("Minor Illusion"): hide it first.
        self.keeps = words(n for n in (stays | unrecorded) - old_names if self.old.search(n))
        self.terms = words(t for group, items in self.locked.items()
                           if group not in ("files", "fields", "name_prefixes", "fixed_names") for t in items)
        self.numbers = re.compile(r"\d+|\b(?:" + "|".join(NUMBER_WORDS) + r")\b")
        self.rules = re.compile(r"\b(?:" + "|".join(RULE_WORDS) + r")\b")

    @staticmethod
    def key(row):
        return "/".join(row.get("url", "").split("/")[-2:])

    def run(self):
        for path in self.files:
            if path.name in self.locked["files"]:
                self.problems.append(f"{path.name}: a locked file")
                continue
            source = {r["index"]: r for r in load(SOURCE / path.name)}
            rows = load(path)
            seen = Counter(r.get("index") for r in rows)
            self.problems += [f"{path.name}: {i} appears {n} times" for i, n in seen.items() if n > 1]
            names = {i: r["name"] for i, r in source.items()}
            for row in rows:
                where = f"{path.stem.removeprefix('5e-SRD-')} {row.get('index')}"
                en = source.get(row.get("index"))
                if en is None:
                    self.problems.append(f"{where}: not an SRD record")
                    continue
                names[row["index"]] = row.get("name", en["name"])
                self.compare(en, row, where, top=True)
            if path.name != "5e-SRD-Levels.json":
                for index, row in source.items():
                    want = self.glossary.get(self.key(row), row["name"])
                    if names[index] != want:
                        self.problems.append(f"{path.name} {index}: name is '{names[index]}', glossary says '{want}'")
            same = defaultdict(set)
            for index, name in names.items():
                same[name].add(source[index]["name"])
            self.problems += [f"{path.name}: '{n}' is used for {sorted(o)}" for n, o in same.items() if len(o) > 1]

    def compare(self, en, new, where, field=None, top=False):
        if isinstance(new, dict):
            if not isinstance(en, dict):
                self.problems.append(f"{where}: English has no object here")
                return
            for key, value in new.items():
                if key not in en:
                    self.problems.append(f"{where}.{key}: not an SRD field")
                elif key in self.locked["fields"]:
                    if value != en[key]:
                        self.problems.append(f"{where}.{key}: locked field changed")
                elif is_link(en) and not top and key == "name":
                    if value != en[key]:
                        self.problems.append(f"{where}.{key}: don't rename links")
                else:
                    self.compare(en[key], value, f"{where}.{key}", key)
        elif isinstance(new, list):
            if not isinstance(en, list) or len(en) != len(new):
                self.problems.append(f"{where}: list differs in length from English")
                return
            for i, value in enumerate(new):
                self.compare(en[i], value, f"{where}[{i}]", field)
        elif isinstance(new, str) and isinstance(en, str):
            if field != "name":
                self.text(plain(en), plain(new), where, (where.split()[0], where.split(".")[-1]) in FLAVOR and where.count(".") == 1)
        elif new != en:
            self.problems.append(f"{where}: {en!r} changed to {new!r}")

    def text(self, en, new, where, flavor=False):
        for wrong, right in SOURCE_ERRORS.items():
            en = en.replace(wrong, right)
        new = self.new.sub("#", self.keeps.sub("#", new))
        left = self.old.findall(new)
        if left:
            self.problems.append(f"{where}: old name left: {sorted(set(left))}")
        en = self.old.sub("#", self.keeps.sub("#", en))
        for label, pattern, lower, out in (("numbers", self.numbers, True, self.problems),
                                           ("locked terms", self.terms, False, self.problems),
                                           ("rule words", self.rules, True, self.warnings)):
            a = Counter(pattern.findall(en.lower() if lower else en))
            b = Counter(pattern.findall(new.lower() if lower else new))
            if a != b:
                (self.warnings if flavor else out).append(f"{where}: {label}: missing {dict(a - b)}, extra {dict(b - a)}")
        if len(new) > len(en) * 1.5 + 100:
            self.warnings.append(f"{where}: {len(new)} characters, English has {len(en)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    check = Check(*sys.argv[1:3])
    check.run()
    for line in check.warnings:
        print("warning:", line)
    for line in check.problems:
        print("PROBLEM:", line)
    print(f"{len(check.files)} files, {len(check.problems)} problems, {len(check.warnings)} warnings")
    sys.exit(1 if check.problems else 0)
