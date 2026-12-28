# The rules in force

One page for each topic: what a change must respect, why, and what was refused. Git keeps what a page said before.

| Page | The question it answers |
|---|---|
| [Secrets and privacy](secrets.md) | Where Opium keeps what opens its user's accounts, and who may hear what |
| [Settings and data](data.md) | What keeps the user's files from being lost, from one build to another |
| [Honesty towards the services](services.md) | How Opium talks to Apple Music, SoundCloud and the others |
| [Protected songs](drm.md) | What Opium may do with songs that come encrypted, offline too |

Only these four are written: they serve while Opium waits for uwui, the owner's UI framework, and outlive the move.
**For every other topic, the ADRs in force still rule**: the [list](../adr/README.md#topics-without-a-page) names them. A milestone that
touches one of these topics writes its page first.

`scripts/rules.py <path>` names the pages that concern a file. Without a path it checks each page's form and length, and that the
paths and the code's names it cites still exist; `scripts/check.sh` runs it so. It cannot tell that a rule is true.
For a file that Opium keeps in its user's profile, ask about the crate that writes it, which the
[architecture](../ARCHITECTURE.md#the-files-opium-keeps) names.

## Changing a rule

- **The page changes in the commit that changes the rule**, the new rule in the place of the old one. The commit's message says what
  changed and why: there is no other record, and no new ADR.
- **`(owner)` after a rule**: the owner decided it, and alone changes it. The others change with a reason, told in the report or the
  pull request.
- **A decision of the owner's** goes on its topic's page in the commit that applies it, or at once under *Not built yet*, which says
  what brings the rule and what holds until then.
- **A rule that contradicts another, or the code**: the later rule when that is plain, else ask the owner. Never both.
- **A rule that a type, a test or a lint holds whole leaves the page.**

## Writing a page

```markdown
# The user's settings and data

Concerns: `crates/synced`, `crates/opium-core/src/files.rs`

- **A deletion is final** (owner): a playlist deleted never comes back. Refused: an undo across devices, which needs… Checked by
  `a_deleted_playlist_stays_deleted_whatever_was_done_to_it_meanwhile`.

## Not built yet

- **Every play is kept**, at Stage 7. Until then, the latest 100 songs.
```

- **A rule is what a change must respect and a newcomer would undo**: what holds, with its conditions; why; what was refused, if someone
  would try it again; what checks it. One to four sentences.
- **Not on a page**: how the code does it, a figure or a contract that the code states, history.
- **Under 1,000 words**, one question a page. A rule has one page; the others link to it.
- Read the topic's ADRs again beside the page before you trust it: the usual fault is a condition dropped.
