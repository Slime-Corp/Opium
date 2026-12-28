# Plan

What is being worked on now, in one page. Direction is in [`ROADMAP.md`](ROADMAP.md), the rules in [`rules/`](rules/README.md), what is
known to fall short in [`debt.md`](debt.md). A *stage* is a step of the roadmap; a *milestone* is a small, verifiable step of a stage.
A milestone ends as [`AGENTS.md`](../AGENTS.md#done) says; its text then goes, and Git keeps it.

## Now

**Nothing is in progress: Opium waits for its port to uwui**, the owner's UI framework, which comes after SlimeEngine's Stage 6d. Stage 1 and
the milestones of the wait are done. Meanwhile Opium fixes only a loss of data, a crash, a security flaw or a service that stops working. A session told only to go on says so and asks the owner,
unless the field watch below is due.

## Next

- **By 2027-01-08, the field watch** ([ADR-0056](adr/0056-the-field-watched-every-two-months.md)): a session of its own, which builds nothing.
  Each watch moves this date two months on.
- **Stage 5, the move to uwui**, once SlimeEngine's Stage 6d is done ([what it holds](ROADMAP.md#stage-5--on-uwui)). It opens with a session
  that designs what depends on uwui and cuts the stage into milestones. The stages after it follow in the [roadmap's order](ROADMAP.md#4-stages).

## Waiting for the owner

- **A SoundCloud song served encrypted**, played once: the code that decrypts it was written again, and has not played one since.
- **The desktop's id after the repository's move**, before Stage 2 applies it: the repository is at `Slime-Corp/Opium` since 2026-12-25, and
  Flathub ties an id to that address. It would be `io.github.slime_corp.Opium` rather than the `io.github.honeyslatt.Opium` of
  [ADR-0049](adr/0049-the-apps-names-and-its-desktop-id.md). The phone's id stays: another id would be another app, without its data.

## Ideas

For the owner to pick; none is planned.

- **CI's disk freed only when needed**: runners had 86 to 89 GB free on 2026-11-18 and the jobs use
  16 at most; freeing below about 40 GB free would save 1 to 6 minutes a job
  ([measured](measurements.md#cis-android-job-with-the-kotlin-and-the-apk-kotlins-ci-2026-11-18)).
- **Connect's tests made lighter**: two of them send 100,000 songs between two devices in a build
  without optimisation, 2 minutes and 1 GB on 2026-12-25; `connect` and `synced` built with
  optimisation for the tests alone may cut it. To measure first.
- **A gallery of every component in each theme**, captured off screen: the look approved on
  captures, reference images for CI. On the desktop, with uwui.
- **A crash report of the app's own**: a panic hook writing what the user can attach to an issue;
  the phone's now, the desktop window's with uwui.
- **What Kopuz has and Opium lacks** ([licence audit](audits/2026-11-05-licence.md)): stations
  seeded by a playlist, and Apple's requests in the user's language (Opium asks in English).

Driving Opium by an agent is no idea to pick: it comes with uwui's MCP server
([ADR-0065](adr/0065-todays-windows-frozen-until-uwui-replaces-them.md)), and a Macrobenchmark module for the phone with its prototype, in Stage 5
([ADR-0066](adr/0066-opium-moves-to-uwui-before-anything-else.md)).
