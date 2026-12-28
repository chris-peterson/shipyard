# Changelog

What changed for a repo that calls shipyard's workflows and actions. Written
under `## Unreleased` when cutting a release; the release retitles that section
and publishes it as the release body, so this file and the release say one thing.
See [Cutting a release](https://chris-peterson.github.io/shipyard/#/releasing).

shipyard is pinned by ref, so a version here is a tag you can point `uses:` at.
`vX.Y.Z` is immutable; `vX` moves to the newest release on its line. Two majors
are live while the projection shape is piloted: `v1` is the workflow-only shape,
`v2` is everything below.

## Unreleased

### Added

- **A plugin can declare optional dependencies.** A top-level
  `optionalDependencies:` in `plugin.yml` projects into `plugin.json`, taking
  the same entries as `dependencies:`. Claude Code 2.1.331 and later installs
  those plugins too, and the user can disable or uninstall each one on its own.
  They get the checks `dependencies:` gets, the marketplace allowlist included,
  and a plugin listed in both fails the projection.

## 2.15.0

### Added

- **A roster entry can name a plugin's folder and keep it off the catalog
  page.** `plugins.yml` takes a mapping beside a bare name:
  `{name, path, catalog}`. `path:` points at the folder of the repository the
  plugin's `plugin.yml` sits in, and `marketplace.json` publishes that plugin
  as a `git-subdir` source, so Claude Code installs the folder alone.
  `catalog: false` keeps a plugin out of `plugins.js` and the catalog's groups
  while the marketplace still installs it. Any other key still fails the
  roster.

### Fixed

- **`validate` passes a plugin with files in `bin/`.** Since Claude Code
  2.1.346 the validator notes that claude.ai refuses such a plugin, in one
  headerless line under a `Validating plugin: <root>/bin` section of its own,
  and still passes it. shipyard read that line as one it couldn't classify and
  failed the plugin. It's now a note, which never gates; the pass line counts
  it the way it counts advice. A headerless line under any other section still
  fails.
- **`validate` passes a skill that declares hooks.** Claude Code 2.1.348 lists
  them under a `Runs:` block beside `Provides:`, and shipyard failed the plugin
  on a block it didn't know. `Runs:` is now inventory, which never gates.
  `actions/project` pins the validator at 2.1.348 (from 2.1.326).

## 2.14.0

### Added

- **`hooks.yml` declares hooks modules.** A plugin that ships code Claude Code
  loads as a hooks module lists it under a top-level `modules:`, as a path
  relative to `hooks/` (`./register.ts`) or a mapping with `path:` and
  `description:`. `gen-hooks-json` writes them to `hooks.json`'s `modules`
  list, after `hooks`, and leaves `hooks` out when only modules are declared.
  A `hooks.yml` with no `modules:` projects exactly as before. A path that
  doesn't start with `./`, a file type Claude Code doesn't load, or an unknown
  field fails the projection, naming the entry. `gen-describe` lists each
  module beside the hooks, keyed by its file's stem, and adds it to the
  wiring line; `build-docs` gives it a section on the hooks page with its
  source.
- **`validate` reads a hooks module's report.** The validator prints what it
  read off each module (the events it hooks, the `$` calls it makes) under
  `hooks.json` with no header. shipyard failed those lines as unreadable; they
  are now inventory, which never gates. The module's own type check still
  gates like any other warning.

### Fixed

- **`validate` passes on Claude Code 2.1.326.** The validator now prints a
  `Provides:` block listing a plugin's skills and hooks, and an `About these
  checks:` note when it takes a README from the repository root. shipyard read
  both as blocks it couldn't classify and failed every plugin with a skill or
  hook. They're now read as inventory, which never gates. `actions/project`
  pins the validator at 2.1.326.

### Changed

- **`gen-events-json` fails when a plugin subscribes to a key nothing
  publishes.** The events contract always called this a build failure, but the
  projection only listed it on the catalog page, so a typo or a renamed
  publisher could sit there unnoticed. The catalog is still written before it
  fails, so a local build renders the page naming the defect. A published key
  nobody subscribes to stays a warning. `generate` on an aggregator now runs
  this projection last, so the other data files are written either way.

## 2.13.1

### Fixed

- **Docs deploys no longer fail on a missing or duplicate `github-pages`
  artifact.** `deploy-docs.yml` builds and deploys in separate jobs, retries the
  deploy once when the artifact isn't listed yet, and names the artifact for the
  run attempt, so re-running a failed deploy works instead of finding two
  artifacts. A release whose docs job went red can now be fixed with a re-run.

## 2.13.0

### Added

- **`shipyard list` shows what bridge.ai ships.** One row for the marketplace
  and one per plugin, with its type, category, version, contents (skills,
  rules, hooks, commands, and whether it has a CLI), and description. It reads
  the live site's catalog by default; `--json` prints every field, `--type
  plugin` narrows it, and `--root <marketplace checkout>` reads a checkout that
  hasn't deployed yet. The bundled plugin's `/shipyard:list` skill runs it.
- **`gen-catalog-json` publishes that catalog.** An aggregator's `generate`
  now writes `docs/catalog.json`, a versioned, machine-readable form of what
  the doc site shows. A marketplace whose deploy calls the projectors one by
  one adds `shipyard gen-catalog-json` beside `gen-plugins-js`. An optional
  `title:` in `plugins.yml` names the catalog (bridge.ai); it falls back to
  `name:`.
- **zsh tab completion.** `shipyard completions zsh` installs it, and plugin
  names complete from the roster. The script is generated from shipyard's own
  parser, so a new command completes as soon as it exists.

### Changed

- **The bundled plugin has its own version, starting at 0.1.0.** A release no
  longer copies shipyard's version into `plugin/plugin.yml`. It still
  regenerates the plugin's `plugin.json`.

## 2.12.0

### Added

- **A template for skills that narrate their own steps.**
  `templates/execute-quietly.md` is a guide a plugin copies in and links from
  its skills: run the steps, lead with the bottom line (BLUF), show the result
  and the drafted artifact, and fold deterministic steps into one script call so
  there is less to narrate.

### Changed

- **A release teaser keeps its code spans.** `gen-artifacts-json` used to strip
  every backtick from the headlines it lifts out of a release's notes, so
  `/anchor:commit` and `diff.tool` reached a catalog as bare prose. They keep
  their backticks now, and a headline that would be clipped mid-span ends
  before the span instead. A consumer that shows a teaser as plain text will
  show the backticks; render them as code.

### Fixed

- **A teaser reads a wrapped bullet whole.** A bullet, paragraph, or alert
  that wrapped onto a second line was read from its first line alone, so a
  headline could end mid-sentence (rig 0.1.0's ended at "and").

## 2.11.0

### Added

- **`shipyard onboarding <name>`** reports what a plugin still needs before its
  marketplace ships it: its group and listing in `plugin.yml`, the repo's
  homepage, Pages, and dispatch secret, its place in `plugins.yml`, the
  marketplace README, the hub page `plugins.yml` names under the new optional
  `hub:` key, and a release. Each gap prints with its fix. It finds the
  marketplace from `--root`, the current directory, or the one sibling checkout
  holding `plugins.yml`, so it runs from inside a plugin checkout too.
- **`shipyard dispatch-secret [<name> ...]`** sets the marketplace dispatch
  token on every plugin on the roster, or the ones named. The token comes from
  `$MARKETPLACE_DISPATCH_TOKEN` or a silent prompt, reaches `gh` on stdin, and is
  checked first: it must authenticate and be able to dispatch to the
  marketplace, or nothing is written.
- **A justfile is shipyard's front door.** Bare `just` lists the marketplace
  chores (`onboarding`, `dispatch-secret`, `roster`), the reads against a plugin
  checkout, and shipyard's own tests, docs, and release, each running this
  checkout's shipyard from a `.venv` the first recipe creates.
- **shipyard bundles a Claude Code plugin** in `plugin/`, whose
  `/shipyard:add-plugin` skill walks a plugin through those gaps. Load it with
  `claude --plugin-dir plugin` or a rig pin. The release writes shipyard's
  version into it.

- **plugin.json carries `icon`.** An `icon:` at the top of `plugin.yml`, the
  path to an image inside the plugin, now projects into `plugin.json`, where
  Anthropic's plugin directory and marketplace catalogs read it.
- **The icon is the docs site's favicon.** `build-docs` copies it to
  `docs/favicon.<ext>` and links it from the generated `index.html`, so an icon
  kept beside the manifest (`.claude-plugin/icon.svg`, where Claude Code looks
  for one) needs no hand-kept copy in `docs/`.

### Changed

- **`actions/project` validates with Claude Code 2.1.314** (from 2.1.281). Its
  ruleset decides which warnings a plugin's `validate: accept:` has to name: it
  warns on a hook command that leaves `${CLAUDE_PLUGIN_ROOT}` unquoted, and it
  checks the icon file itself.
- **The plugin directory's checks never gate.** 2.1.314 prints what
  Anthropic's plugin directory would refuse or flag in a submission (a missing
  icon, a missing LICENSE) in a section it says doesn't change the result.
  `validate` reports and counts those findings the way it does advice, rather
  than failing on them as warnings.

### Fixed

- **A source's link to a hand-written docs page resolves on the site.** A
  `SPEC.md` or skill linking a page you keep under `docs/` (`docs/guide.md`,
  the path a checkout reader follows) is rewritten to that page's route, where
  `build-docs` used to leave it as written and fail the link check on it.

## 2.10.0

### Added

- **`deploy-docs.yml` takes an optional `ref`** to build from, defaulting to
  the commit that triggered the caller.

### Fixed

- **A release deploys the plugin's docs.** The release commit is pushed with
  `GITHUB_TOKEN`, which starts no workflows, so the push-to-main docs deploy
  never ran for it and the Pages site showed the previous version until the
  next push. `release.yml` now deploys the docs from the tag it cuts. Your
  `release.yml` must grant `pages: write` and `id-token: write` alongside
  `contents: write`, or the Release run fails before it starts.

## 2.9.1

### Fixed

- **A link to a heading's `:id=` anchor passes the docs link check.** docsify
  serves `## Tenets :id=tenets` at `tenets`, and the check now reads it there
  rather than reporting the link as one that 404s.

## 2.9.0

### Added

- **A hooks.yml entry carries Claude Code's per-hook fields.** `args`,
  `async`, `asyncRewake`, `if`, `onFailure`, `shell`, `statusMessage`, and
  `timeout` project into `hooks.json` as written, so `onFailure: block`
  (Claude Code 2.1.295) and a per-hook `timeout` reach the runtime. Any other
  key fails the projection naming the entry and the field, where it used to
  be dropped, and so does an entry with no `event` or `command`.

### Fixed

- **`validate` reads the validator's advice block as advice.** Claude Code
  2.1.295 prints `ℹ Advice (does not change the verdict):`, for example to
  suggest a README install line. shipyard read those findings as warnings
  after a warning block and as errors anywhere else, so an advice-only report
  failed the gate. Advice now never gates, and the pass line counts it. A
  finding under a block header shipyard doesn't recognize fails naming the
  header, instead of taking the kind of the block before it.

## 2.8.1

### Fixed

- **A markdown image on a nested docs page is checked where docsify loads
  it.** docsify resolves `![](…)` against the page's own directory, so
  `docs/guide/page.md` reaches a shared image as `../images/x.png`. The
  build failed that working image and passed the `images/x.png` that 404s;
  it now checks the path the page actually requests. A raw `<img src>` still
  resolves from the docs root.

## 2.8.0

### Added

- **plugin.json carries the listing URLs.** `documentationUrl`, `supportUrl`,
  `privacyPolicyUrl`, and `termsOfServiceUrl` at the top of `plugin.yml` project
  into `plugin.json`. Each must be an http(s) URL; the projection fails naming
  the field otherwise, since `claude plugin validate` passes them unchecked.
  `documentationUrl` defaults to `homepage`, so a plugin whose homepage is its
  docs site ships the link without declaring it.

### Changed

- **`actions/project` validates with Claude Code 2.1.281** (from 2.1.246). Its
  ruleset decides which warnings a plugin's `validate: accept:` has to name, so
  an acceptance for a warning it no longer reports now fails as stale.

### Fixed

- **A docs link marked `:ignore` is checked as a file, not a route.** docsify
  hands `[Lab](lab/index.html ':ignore')` to the browser as written, so the link
  works when `docs/lab/index.html` ships. `build-docs` looked it up as a page at
  `lab/index.html.md` and failed the build; it now passes when the file is in
  the published tree, fails naming the file when it isn't, and leaves the link
  as written instead of rewriting it to a route.

## 2.7.0

### Added

- **A plugin that declares interop events gets a generated `docs/events.md`.**
  `build-docs` renders a section per event from `plugin.yml`'s
  `events.publishes` — the fully-qualified key, when it fires, its fields, and
  the hook snippet a subscriber registers — the same way it already renders the
  hooks page. Each section carries an explicit anchor, so a subscriber can be
  pointed at one event rather than the page.
- **`gen-events-json` pairs the two halves of an event across the suite.** Each
  plugin declares its own side (a producer in full, a consumer naming only the
  key it depends on) and the catalog matches them into `docs/events.json`. It
  runs under `generate` for any aggregator. Keys with one end are named
  separately: `subscribed_only` is a defect, a typo or a publisher renamed out
  from under it; `published_only` is usually a rollout mid-flight, since the two
  ends ship from separate repos.
- **A declared event field can say it may be empty.** A plain string stays
  shorthand for a required string; the expanded form takes `describe`, `type`,
  and `optional`. Without it the generated table asserted every field was always
  set, which a consumer would only find out was untrue at runtime.

## 2.6.1

### Fixed

- **A release in the growth view links the page its tag published.** Each
  release in the projection carries a `url`, resolved through the roster's
  `source:` template rather than fetched from the forge — the same link for a
  retirement's last release. `gen-artifacts-json` emitted none, so a catalog
  rendering one sent every release link to `<site>/undefined`.

## 2.6.0

### Added

- **`gen-artifacts-json` projects an aggregator's growth view.** The rolling
  artifact log a catalog declares (`plugins.yml`'s `artifacts:`) plus its spokes'
  releases become `docs/artifacts.json`: a weekly-bucketed total per plugin, one
  entry per dated change point, and every release the spokes have tagged. A
  release's notes come from the `## <version>` section of the spoke's
  CHANGELOG.md and its instant from the tag, so the projection reads the
  checkouts it was given and needs no forge call to find out what shipped. It
  runs under `generate` for any aggregator that declares a log.
- **`changelog.teaser` reduces a section to its headlines.** The alert a section
  leads with, then each `###` bucket and the bold lead-in of its first few
  bullets, as plain text with fenced blocks dropped. It reads the same shape
  `retitle` publishes, so a catalog listing a release beside forty others shows
  what changed without reprinting a document, and a bucket or lead-in convention
  that changes changes in one place.
- **A catalog declares its groups, and a plugin declares which one it is in.**
  `plugins.yml`'s `groups:` carries each group's `key`, `accent` custom property,
  `tag`, and the plugins it has `retired:`; membership is the plugin's own
  `suite.group`. `gen-plugins-js` emits the groups beside `PLUGINS`, and a
  `suite.group` naming no declared group fails the projection — so a plugin
  cannot reach a catalog that would not render it.
- **`roster --include-retired`** also lists the plugins the groups have retired,
  resolved through the same URL template. Nothing a marketplace publishes names
  them, but an aggregator that plots their history has to have cloned them.
- **`gen-plugins-js` marks a plugin that has a command reference.** A `cli:`
  block is what makes `build-docs` publish one, so the catalog card can send its
  cli mark there rather than to a page that doesn't exist.

### Fixed

- **A changelog section bucketed with `## Fixed` reads as its own notes.** The
  section boundary took any `## ` as the start of the next version, so a section
  whose buckets were written at H2 rather than H3 ended at its first bucket and
  published as empty. It now ends at the next heading that names a version, which
  recovered notes for ten releases across the suite.

### Changed

- **A skill's docs page opens on the command that runs it.** `build-docs` puts
  `/<plugin>:<name>` in a fence directly under the page's title, where docsify's
  copy button lands on it. A reader arriving at the page for a skill wants the
  string to type, and the skill body's H1 names it only in prose.

## 2.5.0

### Added

- **A plugin whose CLI is argparse gets a command reference.** Declare
  `engine: argparse` in `plugin.yml`'s `cli:` block and `gen-cli-manifest` records
  its command and flag grammar the same way it does a hand-written `Usage:` block,
  so the generated `/cli` page and the manifest that guards it are available to
  Python CLIs.

- **`docs/_tags.md`** publishes the home page's marks row on its own, for a site
  whose home page is hand-written rather than the generated `_home.md`. Include it
  with `[](_tags.md ':include')`; the version in it still comes from `plugin.yml`.

### Changed

- **The `cli` mark links to the command reference** wherever that page exists — on
  the plugin's docs home page and on its marketplace card.

- **The docs lead with the release path plugins actually use.** A plugin
  dispatches its own `release.yml`; the local `shipyard release` verb is scoped to
  shipyard. Following the previous guidance published a release without the
  marketplace rebuild the dispatched workflow runs, leaving the catalog stale with
  nothing failing to say so.

### Fixed

- **A skill and a CLI of one name no longer share a description slot.** `cmds`
  entries were keyed on the label with its prefix stripped, so `/beacon:beacon`
  and `beacon` collided and the home page printed the CLI's line on the skill's
  row. The leading `/` now decides which is which.

- **The marks row draws its pills.** Its border and muted text resolved through
  two custom properties the docsify theme doesn't define, and an undefined
  property inside the `border` shorthand invalidates the whole declaration, so the
  marks read as loose words beside the title.

## 2.4.0

### Added

- **The projection job validates the plugin before it commits.**
  `actions/project` runs `claude plugin validate` over the checkout and gates on
  its report, so a source that projects into a manifest Claude Code would refuse
  fails the job instead of landing on your branch. An error always fails; a
  warning fails unless `plugin.yml` names it under `validate: accept:` with a
  required `because`. An acceptance matching nothing in the report fails too,
  since its reason has outlived the warning it explains. The validator's version
  is pinned in the action, because its ruleset reaches every plugin at once.

### Changed

- **`icon` no longer projects into `plugin.json`.** The runtime doesn't
  recognize the key and nothing in shipyard reads it back, so projecting it
  bought every plugin a validator warning to accept for a value that did
  nothing. If you added a `validate: accept:` entry to cover that warning,
  remove it — an acceptance matching nothing now fails the job.

### Fixed

- **The dispatched release keeps shipyard's own checkout out of the release
  commit.** `release.yml` checks shipyard out at `.shipyard`, inside the
  plugin's working tree, and staged that tree with an unqualified `git add -A`.
  `actions/checkout` leaves a `.git` there, so git recorded the directory as a
  gitlink and each release commit landed a submodule the plugin never declared,
  with no `.gitmodules` to describe it. A `.shipyard` entry a past release
  already committed still has to be removed by hand.

## 2.3.1

### Fixed

- **`shipyard release --root <elsewhere>` publishes to the repo it was pointed
  at.** `gh` reads which repo it acts on from its working directory, and only
  that call was untargeted, so a release cut from outside the target checkout
  bumped, tagged, moved the alias, and pushed the right repo, then published the
  notes as a release on whichever repo the shell was sitting in.

## 2.3.0

### Added

- **A plugin can declare who it reaches.** A `relevance:` block under
  `marketplace:` in `plugin.yml` projects into the plugin's marketplace entry,
  where Claude Code reads it to suggest the plugin to sessions whose working
  directory, commands, hostnames, files read, or package-manifest dependencies
  match. Nothing surfaces until an administrator allowlists the marketplace in
  `pluginSuggestionMarketplaces`.
- **A plugin can declare the plugins it needs.** A top-level `dependencies:`
  list projects into `.claude-plugin/plugin.json`, so installing the plugin
  installs them too. Entries are a plugin name, or a mapping with `name` and an
  optional npm `version` range and `marketplace`. This is a different field from
  `suite.dependencies`, which draws the doc site's soft-edge graph and installs
  nothing.
- **A marketplace can allow its plugins to depend across marketplaces.**
  `allowCrossMarketplaceDependenciesOn:` in `plugins.yml` publishes into
  `marketplace.json`, and `gen-marketplace-json` checks each plugin's
  cross-marketplace dependency against it — so one that would fail at install
  fails at projection instead.
- **Both blocks are validated where Claude Code stays silent.** A misspelled
  signal name, an unknown key under `relevance`, a repeated pattern, a `version`
  that isn't a semver range, a misspelled key on a dependency object, and a
  self- or duplicate dependency are all errors. Claude Code loads past every one
  of them and reports none, so the plugin quietly does less than its owner
  wrote. [Suggestions and dependencies](https://chris-peterson.github.io/shipyard/#/suggestions-and-dependencies)
  has the split against `claude plugin validate --strict`.

### Fixed

- **`shipyard release` names the flag, not a heading, when `--bump` set the
  level.** The preview line read ``(major, from `### --bump`)``, which reads as a
  heading in the notes that decided it.

### Known gaps

- **A `version` constraint doesn't resolve yet.** Claude Code matches ranges
  against `{plugin-name}--v{version}` tags; `shipyard release` writes
  `v{version}`. Declare dependencies without a `version` until the release flow
  writes the prefixed tag.

## 2.2.0

### Added

- **`shipyard release` cuts a release from your own checkout**, in two runs of
  one command. The first reads the commits since the last `vX.Y.Z` tag and
  drafts them into `CHANGELOG.md` under `## Unreleased`, with the sections to
  sort them into; you rewrite those lines into notes; the second prints the
  version, the exact body it will publish, and the refs it will write, asks
  once, then commits the notes and the bump as one commit, tags it, pushes both
  atomically, and publishes. Which half runs is decided by the file rather than
  a flag, so re-running is how you advance and how you resume after a failure.
- **The bump level is read back from the notes**, not chosen in a form. A
  `### Removed` or `### Breaking` heading with content under it means major,
  `### Added` or `### Deprecated` means minor, anything else patch; empty
  headings left by the draft don't count. The level and the heading that decided
  it print above the confirmation, which takes `major`, `minor`, or `patch` as
  an answer, and `--bump` overrides outright.
- **Every refusal now happens before the first write**, in the checkout: a
  worksheet still unsorted, an empty `## Unreleased`, a version already tagged,
  a `plugin.json` that disagrees with `plugin.yml`, unpushed commits, a dirty
  tree outside the changelog, a `vX` alias that is also a branch, `gh` not
  authenticated. Each of these was a red run to open and read, and the alias
  check in particular used to fire *after* the bump commit already existed.
- **A release no longer runs the plugin's own build.** It checks the projections
  it can check with pyyaml alone — `plugin.json` and `hooks.json` — and refuses
  when one disagrees with its source, because that is the projection job's commit
  to make. The CLI manifest is excluded by design: verifying it means running the
  plugin's CLI. The step this replaces ran the full `generate` inside the release
  job on a checkout with nothing built ahead of it, so a plugin whose committed
  entry point imports its dependencies at runtime saw the CLI exit non-zero and
  the release die before it committed the version bump — a failure that had to be
  worked around in the plugin's own `cli: invoke:`.
- **`notify-marketplace.yml`** is the reusable workflow a converted plugin calls
  on `release: published`, holding the one part of a release that needs a repo
  secret. A plugin's whole release.yml becomes four lines.

### Changed

- **The release commit carries the notes, the version, and the projected
  `plugin.json` together**, so the compare link between two tags contains the
  changelog entry for the newer one. The branch and its tag are pushed in one
  atomic transaction, so no window exists in which the tag names a commit that
  is not there yet.
- **`stage-release` is the new name of the pure step** the dispatched
  `release.yml` calls (it was `release`, which is now the local driver). Callers
  of `release.yml` are unaffected — the workflow pins the shipyard line it
  belongs to, so the rename travels with it.

### Removed

- **`cut-release.yml`.** shipyard releases itself with `shipyard release`, the
  same command it gives a plugin, including the `vX` alias move its own
  consumers pin. `release.yml` stays for plugins that have not converted.

## 2.1.0

### Added

- **`docs: pre_render:`** declares command(s) a plugin runs itself, from its
  root, before `build-docs` renders or link-checks anything — for pages
  shipyard has no renderer for (a CLI-specific gallery, a domain table built
  from a plugin's own source). Without it, a plugin publishing such a page had
  to get its own CI job's step order right independently at every call site
  that reaches `build-docs` (`build-docs` itself, and `generate`, which runs it
  internally) — and ClaudeWatch's conversion shipped that wrong in three of
  four places before the gap was worth closing here instead of in every
  consumer.
- **`cli:` gains `lede`, `groups`, `examples`, and `notes`** — a CLI's
  generated reference page can be organized into sections with a lede,
  worked examples, and per-command prose, instead of the flat alphabetical
  list `--help` alone produces. Declared in `plugin.yml` beside `invoke`,
  `engine`, and `manifest`; declaring nothing keeps today's flat page. The
  generator refuses any disagreement with what the CLI actually documents —
  a group naming a command the help doesn't have, or a documented command in
  no group, fails the run rather than shipping a page silently missing it.
  The committed manifest stays pure grammar (the declared organization is
  merged in only when `build-docs` renders the page), so a diff to it is
  still always a change to the CLI's contract, and every manifest written
  before these fields stays valid under the unchanged `v1` schema.

## 2.0.0

### Changed

- **Every generated artifact is written by CI.** `actions/project` runs the
  projectors on each push and commits the result to the branch, so a committed
  artifact matches its source at all times instead of only after a release, and
  the diff a reviewer approves is the change that lands. `hooks.json` had no CI
  writer at all before this, so a merged `hooks.yml` edit shipped a mismatched
  `hooks.json` to every install.
- **Resource paths are declared in `plugin.yml`, not passed in.** Name them under
  `docs: resources:`. The `resources` input is gone from `actions/build-docs`,
  `actions/project`, and `deploy-docs.yml`. Every projector input now comes from
  the checkout, which is what lets a local run reproduce CI's exactly.
- **`generate` writes and only writes.** `--dry-run`, every generator's
  `preview()`, and the `preview.yml` workflow are gone. The branch carries the
  real projection, so the diff is the preview.
- **`gen-cli-manifest` has no `--check` gate**, and `preview.yml`'s `cli-build`
  input went with it. The grammar reaches the diff by being pushed there.

### Added

- **`gen-cli-manifest`** records a CLI's documented grammar as a committed
  manifest, and `build-docs` renders it as a command reference page. Declare the
  CLI in `plugin.yml`'s `cli:` block.
- **A local read of the projection.** `uvx --from
  'git+https://github.com/chris-peterson/shipyard@v2' shipyard generate` runs the
  same CLI the action runs, with no checkout and no install — for seeing why a
  projection job went red. It reads; CI stays the only writer.

### Fixed

- **`deploy-docs.yml` and `release.yml` pinned the wrong line.** Each names
  shipyard itself, and both said `v1`. With two majors live, a caller at `@v2`
  would have built its docs with v1's renderer and run v1's generators over its
  sources during a release.
- **Malformed source failed as a traceback.** A `hooks.yml` written as a bare
  list died with `AttributeError: 'list' object has no attribute 'get'`. The file
  and the shape it needed are now named.
- **`gen-describe` filed `describe:` under the wrong key.** The block was
  appended at end-of-file, so a `plugin.yml` with anything after `suite:` got it
  nested under that key instead — valid YAML with `suite.describe` absent, and
  the projections reading it silently empty. A `suite:` written inline
  (`{sessions: []}`) produced a file that no longer parsed at all.

### Migrating from `v1`

A repo on `@v1` keeps working; nothing here reaches it. To move:

1. Replace the `preview.yml` caller with a projection job: grant it
   `contents: write`, check out `${{ github.head_ref }}`, run your own build,
   then `chris-peterson/shipyard/actions/project@v2`.
2. Move any `resources:` input into `plugin.yml`'s `docs: resources:`.
3. Delete `scripts/shipyard` and any `just` target or pre-commit hook that ran it.
4. Git-ignore rendered `docs/`, so the projection doesn't commit it.
5. Repin the remaining callers at `@v2`.
