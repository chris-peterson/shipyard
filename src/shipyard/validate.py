"""Run Claude Code's own validator over the target checkout.

`claude plugin validate` reads the manifest a plugin ships and the frontmatter of
every skill, agent, and command beside it, and reports what Claude Code will
reject or silently ignore at load time. That ruleset belongs to the runtime and
moves with it, so shipyard runs the validator rather than restating its checks —
the same reason `gen-cli-manifest` invokes a CLI instead of parsing its source.

It needs no credentials, no config, and no network: it reads files off disk.

The verdict shipyard reports is stricter than the validator's own exit code and
looser than its `--strict`. An **error** always fails. A **warning** fails too,
unless the plugin's manifest accepts it by name:

    validate:
      accept:
        - warning: root
          because: >-
            CLAUDE.md at the root is this repo's own agent instructions, not
            shipped context. Claude Code auto-loads it.

`--strict` alone can't express that, and dropping to the default exit code lets
every warning through forever. Accepting one names it in the source of record,
with the reason beside it, where a reviewer sees it. Anything unnamed is new, and
new is what a gate is for.

An acceptance that no longer matches anything is an error as well. The reason it
records has outlived the warning it explains, and the next reader would take it
for a live exception.

**Advice** never fails. The validator prints it in a block of its own that it
says does not change the verdict, and its exit code agrees, even under
`--strict`. The report printed above the verdict carries it, and the pass line
counts it so it isn't lost in the log.

**Plugin directory checks** never fail either. They are what Anthropic's plugin
directory refuses or flags in a submission (a missing icon, a README with no
install line), printed in a section of their own that the validator says does
not change the result. They're reported and counted the way advice is.

**Inventory** never fails, and isn't a finding about the plugin at all. Since
Claude Code 2.1.326 the validator lists what the plugin provides (`Provides:`,
one line per skill or hook) and, inside the directory section, notes how it ran
the checks (`About these checks:`, such as which repository root a README was
taken from). Neither says anything is wrong, so neither gates or is counted.
Since 2.1.348 it lists what runs on the plugin's behalf beyond that (`Runs:`,
such as a hook a skill declares in its frontmatter), which is inventory too.
A hooks module's report is inventory too: under `hooks/hooks.json`, with no
header, one line per thing the validator read off the module (`./register.ts
hooks: session.start`, `./register.ts calls: $.ui.toast`). What the module's own
type check finds is reported under a section of its own, in an ordinary warning
block, and gates like any other warning.

A **note** never fails either. Since Claude Code 2.1.346 the validator notes a
plugin that ships files in `bin/`: Claude Code loads it, but claude.ai refuses
it. The note has no header; it's one line under a section of its own,
`Validating plugin: <root>/bin`, and the verdict stays a pass. It's reported and
counted the way advice is. Any other headerless line is still UNREAD.
"""
from __future__ import annotations

import pathlib
import re
import shutil
import subprocess

from . import _validate
from ._aggregate import MANIFEST, is_aggregate, load_manifest
from ._common import load_plugin, plugin_root

TOOL = "claude"
ARGS = ("plugin", "validate")

# The validator's report, line by line. `Validating <what>: <path>` opens a
# section; a `Found N errors:`/`Found N warnings:`/`Advice (...):` header opens
# a block within it; `❯ <field>: <message>` is one finding in that block.
# `Plugin directory checks for <path>. …` opens the directory section, whose
# blocks use the same headers and run until the line that closes it.
SECTION = "Validating "
DIRECTORY_SECTION = "Plugin directory checks for "
DIRECTORY_END = "These plugin directory checks"
ERROR_MARK = "✘"    # ✘
WARN_MARK = "⚠"     # ⚠
ADVICE_MARK = "ℹ"   # ℹ
PASS_MARK = "✔"     # ✔
FINDING = "❯"       # ❯

# Advice never changes the validator's exit code, even under `--strict`, so it
# never gates here either. Nor does inventory: a header in INVENTORY_HEADERS
# lists what the plugin provides or how the checks ran, not a problem with it.
# A finding under a header this grammar doesn't name is UNREAD and fails the
# gate: whether it should gate depends on a kind only the validator knows, and
# borrowing the previous block's would be a guess.
ERROR, WARNING, ADVICE, DIRECTORY, INVENTORY, NOTE, UNREAD = (
    "error", "warning", "advice", "directory", "inventory", "note", "unread")
INVENTORY_HEADERS = ("Provides:", "Runs:", "About these checks:")
# A headerless line naming a hooks module (`./register.ts hooks: …`) is that
# module's report. The suffixes are gen_hooks_json.MODULE_SUFFIXES.
MODULE_REPORT = re.compile(r"^\./\S+\.(?:ts|tsx|js|mjs) ")
# A headerless line under `Validating plugin: <root>/bin` is the validator's note
# that claude.ai refuses a plugin with files in bin/. Claude Code loads it, and
# the verdict stays a pass, so it never gates. The section, not the wording,
# identifies it: a reworded note still lands here, and a headerless line in any
# other section stays UNREAD.
NOTE_SECTION = "plugin"
NOTE_DIR = "bin"

# Every report ends in one of these. Requiring it is what separates "the
# validator looked and found nothing" from "something else ran": a first-run
# banner, a stub on PATH, a build that exits 0 having done nothing. Both read as
# a clean pass from the exit code alone.
VERDICTS = ("Validation passed", "Validation failed")

ACCEPT_FIELDS = ("warning", "because", "path")
REQUIRED = ("warning", "because")


class Finding:
    def __init__(self, kind: str, field: str, message: str, source: str,
                 header: str = ""):
        self.kind = kind
        self.field = field
        self.message = message
        self.source = source
        self.header = header

    def __repr__(self) -> str:  # pragma: no cover - diagnostics only
        return f"Finding({self.kind}, {self.field}, {self.source})"


def parse(output: str) -> list[Finding]:
    """The findings in one validator report.

    Nothing here guesses. A finding outside a block the grammar above names is
    UNREAD, and `run` decides what an unrecognized report means. Inferring a
    finding's kind from wherever it happened to land would make the gate report
    a verdict the validator never gave.
    """
    findings: list[Finding] = []
    source = ""
    section = ""
    header = ""
    kind = UNREAD
    directory = False
    for raw in output.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(SECTION):
            section, _, source = line[len(SECTION):].partition(":")
            section, source = section.strip(), source.strip()
            header, kind, directory = "", UNREAD, False
            continue
        if line.startswith(DIRECTORY_SECTION):
            source = line[len(DIRECTORY_SECTION):].split(". ", 1)[0]
            section = ""
            header, kind, directory = "", UNREAD, True
            continue
        if line.startswith(DIRECTORY_END):
            header, kind, directory = "", UNREAD, False
            continue
        if line.startswith(FINDING):
            body = line[len(FINDING):].strip()
            field, _, message = body.partition(":")
            found = kind
            if not header and MODULE_REPORT.match(field):
                found = INVENTORY
            elif not header and _is_bin_section(section, source):
                found = NOTE
            findings.append(Finding(found, field.strip(), message.strip(),
                                    source, header))
            continue
        # A finding long enough to wrap continues on the next line, and so does
        # the line advice prints for pasting.
        if raw.startswith(" "):
            if findings:
                findings[-1].message = f"{findings[-1].message} {line}"
            continue
        header, kind = line, _block_kind(line)
        if directory and kind in (ERROR, WARNING):
            kind = DIRECTORY
    return findings


def _is_bin_section(section: str, source: str) -> bool:
    return (section == NOTE_SECTION
            and re.split(r"[\\/]", source.rstrip("/\\"))[-1] == NOTE_DIR)


def _block_kind(header: str) -> str:
    if header.startswith(ERROR_MARK) and " Found " in header:
        return ERROR
    if header.startswith(WARN_MARK) and " Found " in header:
        return WARNING
    if header.startswith(ADVICE_MARK) \
            and header[len(ADVICE_MARK):].lstrip().startswith("Advice"):
        return ADVICE
    if header in INVENTORY_HEADERS:
        return INVENTORY
    # `✘ Validation failed` shares its mark with an error header; it ends the
    # report rather than opening a block.
    return UNREAD


def report(root: pathlib.Path) -> tuple[str, int]:
    """The validator's raw report and exit code for `root`."""
    if shutil.which(TOOL) is None:
        raise SystemExit(
            f"shipyard: {TOOL} is not on PATH, so the plugin cannot be "
            f"validated. Install Claude Code "
            f"(npm install -g @anthropic-ai/claude-code).")
    done = subprocess.run([TOOL, *ARGS, str(root)], capture_output=True,
                          text=True)
    return f"{done.stdout}{done.stderr}", done.returncode


def accept_errors(accept, where: str = "/validate/accept") -> list[str]:
    """Violations in one `validate: accept:` list, as messages naming the field.

    `because` is required. An acceptance is a standing exception to the gate, and
    one with no reason beside it is indistinguishable from a warning somebody
    silenced to get a build green.
    """
    if not isinstance(accept, list):
        return [f"{where} must be a list, but it is a {type(accept).__name__}"]

    errors: list[str] = []
    seen: list[tuple[str, str | None]] = []
    for i, rule in enumerate(accept):
        at = f"{where}/{i}"
        if not isinstance(rule, dict):
            errors.append(f"{at} must be a mapping with warning: and because:")
            continue
        for field in sorted(set(rule) - set(ACCEPT_FIELDS)):
            errors.append(f"{at}/{field} is not an acceptance field "
                          f"({', '.join(ACCEPT_FIELDS)})")
        for field in REQUIRED:
            value = rule.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{at}/{field} is required and must be a "
                              f"non-empty string")
        if "path" in rule and (not isinstance(rule["path"], str)
                               or not rule["path"].strip()):
            errors.append(f"{at}/path must be a path within the plugin")
        key = (rule.get("warning"), rule.get("path"))
        if key in seen:
            errors.append(f"{at} accepts {rule.get('warning')!r} a second time")
        seen.append(key)
    return errors


def _accepted(spec: dict, source: str) -> list[dict]:
    block = spec.get("validate")
    if block is None:
        return []
    if not isinstance(block, dict):
        raise SystemExit(f"shipyard: {source} `validate:` must be a mapping, "
                         f"but it is a {type(block).__name__}")
    accept = block.get("accept")
    if accept is None:
        return []
    _validate.raise_if(accept_errors(accept),
                       f"{source} declares acceptances shipyard cannot apply:")
    return accept


def _matches(rule: dict, finding: Finding) -> bool:
    if rule["warning"] != finding.field:
        return False
    where = rule.get("path")
    return where is None or finding.source.endswith(where)


def run(root: str | pathlib.Path | None = None) -> int:
    target = plugin_root(root)
    if is_aggregate(target):
        spec, source = load_manifest(target), MANIFEST
    else:
        spec, source = load_plugin(target), "plugin.yml"
    accept = _accepted(spec, source)

    output, code = report(target)
    # Flushed, because the verdict below leaves on stderr: unflushed, the report
    # it refers to lands after it in a CI log.
    print(output, end="" if output.endswith("\n") else "\n", flush=True)

    if not any(verdict in output for verdict in VERDICTS):
        raise SystemExit(
            f"shipyard: {TOOL} {' '.join(ARGS)} exited {code} without reaching "
            f"a verdict, so nothing was validated. The output is above.")

    findings = parse(output)
    if code != 0 and not any(f.kind == ERROR for f in findings):
        raise SystemExit(
            f"shipyard: {TOOL} {' '.join(ARGS)} exited {code}, and its report "
            f"names no error shipyard could read. The report is above.")

    problems = [f"{f.source}: {f.field}: {f.message}"
                for f in findings if f.kind == ERROR]
    for finding in findings:
        if finding.kind != UNREAD:
            continue
        where = (f"under {finding.header!r}" if finding.header
                 else "outside any block")
        problems.append(
            f"{finding.source}: {finding.field}: {finding.message}\n"
            f"    This finding is {where}, which is not an error, warning, "
            f"advice, or inventory block, so shipyard cannot tell whether it "
            f"gates.")
    for finding in findings:
        if finding.kind != WARNING:
            continue
        if not any(_matches(rule, finding) for rule in accept):
            problems.append(
                f"{finding.source}: {finding.field}: {finding.message}\n"
                f"    Fix it, or accept it in {source} under "
                f"`validate: accept:` with the reason.")
    for rule in accept:
        if not any(_matches(rule, f) for f in findings if f.kind == WARNING):
            problems.append(
                f"{source} accepts the warning {rule['warning']!r}, which the "
                f"validator no longer reports. Drop the acceptance.")

    _validate.raise_if(problems, f"{target} does not pass plugin validation:")
    notes = []
    if accept:
        notes.append(f"{len(accept)} accepted warning"
                     f"{'' if len(accept) == 1 else 's'}")
    advice = sum(1 for f in findings if f.kind == ADVICE)
    if advice:
        notes.append(f"{advice} piece{'' if advice == 1 else 's'} of advice "
                     f"above, which never gates")
    noted = sum(1 for f in findings if f.kind == NOTE)
    if noted:
        notes.append(f"{noted} note{'' if noted == 1 else 's'} above, which "
                     f"never {'gates' if noted == 1 else 'gate'}")
    listing = sum(1 for f in findings if f.kind == DIRECTORY)
    if listing:
        notes.append(f"{listing} plugin directory finding"
                     f"{'' if listing == 1 else 's'} above, which never "
                     f"{'gates' if listing == 1 else 'gate'}")
    print(f"shipyard: {target.name} passes plugin validation"
          + (f" ({'; '.join(notes)})." if notes else "."))
    return 0
