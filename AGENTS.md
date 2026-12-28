# AGENTS.md

For AI agents; what every contributor follows is in [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Project

- Opium is a music player for the computer and the phone: Apple Music, SoundCloud, Navidrome and the user's own files in one library.
  Desktop: Rust, egui, Linux, PipeWire. Phone: Kotlin and Compose over the same Rust core.
- GPL-3.0-or-later, in daily use by its owner, aimed at the general public, never released.
- It handles people's accounts and sign-ins: **safety and honesty towards the services come before features**.
- AI agents write most of it; the owner sets its direction. You remember no past session: the repository tells what you need, and must
  tell a stranger as much.

## Where things are

- [`docs/PLAN.md`](docs/PLAN.md): what to do now.
- [`docs/rules/`](docs/rules/README.md): the rules in force. **Before you change a file, `scripts/rules.py <path>` names its pages: read
  them.** Only four topics have one: secrets, data, services, protected songs. For any other, the ADRs in force rule: the
  [list](docs/adr/README.md#topics-without-a-page) names them. A superseded ADR is history. No new one is written.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md): the parts, the files kept, who owns what.
- [`docs/debt.md`](docs/debt.md): what is known to fall short. Search it before you report a fault.
- [`docs/ROADMAP.md`](docs/ROADMAP.md): to plan, and for the quality bar with its budgets.

The code and its checks are the truth. Where a document and the code disagree, follow the code and say so, unless the document says that
the rule is not built yet.

## Scope until the port to uwui

Opium waits to move to uwui, the owner's UI framework. Until then, and unless the owner asks otherwise:

- Work beyond the current milestone fixes only a loss of data, a crash, a security flaw or a broken service. Start no later stage, nor
  prepare for one.
- **`crates/app-desktop` and the phone's Compose screens (`ui/`) are frozen**
  ([ADR-0065](docs/adr/0065-todays-windows-frozen-until-uwui-replaces-them.md)): change them only for a loss of data, a crash or a security
  flaw, or mechanically where a milestone needs it, showing nothing new. In `app-desktop`, the measuring mode may change too. The phone's Kotlin system
  layer is not frozen.
- Start no other interface framework.

## Commands

```sh
nix develop
scripts/check.sh --fast      # before each commit; says what it skipped
scripts/check.sh             # every check of the desktop, as CI; what "done" needs
scripts/check.sh android     # in `nix develop .#android`: the phone, and the core it shares
scripts/check.sh docs        # the documents alone, in seconds
cargo test -p <crate> <part of a test's name>
cargo run -p app-desktop     # on a throwaway profile only
```

The rest is in [`CONTRIBUTING.md`](CONTRIBUTING.md#commands). Before you run anything, read its [pitfalls](CONTRIBUTING.md#known-pitfalls).
The app runs on a [throwaway profile](CONTRIBUTING.md#a-throwaway-profile), in `agent-headless` where it can; end your instance by its pid.

## Never on your own

Ask the owner first, every time:

- No change on a real account (likes, ratings, library, playlists, sign-in) or to the owner's tags.
- No purchase; no developer example on the owner's sign-ins or CDM (`am`, `sc`, `spike`, `probe`).
- No run [on a copy of the owner's profile](CONTRIBUTING.md#tests-on-a-copy-of-the-owners-profile), which uses the real services.
- No sound on the owner's speakers; never take the sound card exclusively (ALSA `hw:`).
- No touch on the phone without [its checks](CONTRIBUTING.md#the-phone-over-adb), no song played there, no debug APK.
- No change to the downloads or the keyring item "Opium downloads"; no device paired, unpaired or forgotten; never the owner's
  `connect.json` in a test profile.
- No DRM worked around beyond the app: no decrypted song at rest, no capture of the decoded sound, no other CDM or keys.
- No anti-bot measure got around: no refused route retried, no captcha, no fingerprint or address changed.

The owner's Opium may be closed for a test, by MPRIS Quit only, and started again
([how](CONTRIBUTING.md#the-owners-own-window)). Never kill it, nor close another agent's instance or a window through the compositor.

## Rules everywhere

What each page of rules holds is not repeated here.

- Dependencies between crates go one way ([which](docs/ARCHITECTURE.md#dependencies)): only `app-desktop` names egui, `opium-ffi` needs
  nothing of the desktop's, a service knows no other.
- `crates/desktop` holds the workings, `crates/app-desktop` draws: a fix to the workings is never made in the window.
- The window's thread never waits: a `Request` to the backend, a `Reply` back, `desktop::Wake` to redraw.
- Nothing is drawn at rest: animations ask for frames at a capped rate, decorative ones stop unfocused.
- D-Bus is spoken over async-io, never tokio ([ADR-0020](docs/adr/0020-d-bus-over-async-io.md)).
- A new dependency, service or host waits for the owner: say its reason, the alternative weighed, its GPL-compatible licence.
- How code and documents are written: [CONTRIBUTING](CONTRIBUTING.md#how-code-and-documents-are-written). Report drift from the
  architecture or a rule; do not work around it.

## Done

- `scripts/check.sh` passes, and `scripts/check.sh android` if the phone or a crate that `opium-ffi` depends on changed; the program was run on a throwaway profile and
  behaved as expected. New behaviour is tested.
- The budgets touched are measured and met, in [`docs/measurements.md`](docs/measurements.md), with the machine and its other load; the
  [stability scenarios](docs/ROADMAP.md#architecture-and-stability-scenarios) affected are checked.
- The pages of rules, the architecture and the other documents say what is now true; what falls short is in the debt; a change users
  see has its [fragment](changelog.d/README.md).
- `docs/PLAN.md` gives the new status. Ideas outside the work go to its [Ideas](docs/PLAN.md#ideas).
- What was not verified is said, the real services and the phone included, and why.

## Stop and ask

Before a decision that no rule covers, a request against the roadmap, a rule marked `(owner)` or an ADR still in force, a plan or a roadmap that
experience contradicts, a growing milestone, a large rewrite, or a check that needs the owner's accounts, phone, speakers or window: give the options, plain
trade-offs and a long-term recommendation, one decision at a time.

One agent at a time edits the PLAN, the architecture, `Cargo.toml`, `Cargo.lock` and `flake.nix`.
