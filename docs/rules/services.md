# Honesty towards the services

Concerns: `crates/apple-music`, `crates/soundcloud`, `crates/navidrome`, `crates/services`, `crates/fake-services`,
`crates/browser-signin`, `crates/desktop/src/soundcloud_browser.rs`, `crates/desktop/src/backend.rs`,
`crates/desktop/src/backend`, `crates/opium-ffi/src/downloading.rs`, `crates/opium-ffi/src/lib.rs`,
`android/app/src/main/java/io/github/honeyslatt/opium/data/SoundCloudWeb.kt`,
`android/app/src/main/java/io/github/honeyslatt/opium/playback/AppleSource.kt`, `docs/specs`

Opium reaches Apple Music and SoundCloud as their web players do, on its user's own account, without their agreement. A mistake here
costs a real person their account. What may be done with protected songs is in [the rules on DRM](drm.md).

## What is known of a service

- **A behaviour is "verified" only against the real service, with the owner.** A fake (`crates/fake-services`) says what Opium
  expects, and proves nothing of the service. Until then, say "not verified".
- **A behaviour found by reverse engineering cites its source**: a page, a project with its revision and file, or a run with its
  date.
- **Copied code is compatible with the GPL, and says at its top where it comes from**: project, revision, path, copyright, licence.
  Kopuz's code is written again only in a clean room, from [`docs/specs/`](../specs/README.md); the one part still adapted
  from it is `DevTools`, in `crates/browser-signin/src/lib.rs` (owner).
- **An error keeps its kind** (`opium_core::Error`), and code decides by the kind, never by the text. The one exception is the frozen
  desktop window, which knows a lost network by its first words. The kinds are in
  [ADR-0092](../adr/0092-the-errors-kinds.md), which still rules.

## SoundCloud

- **Every change goes through a `soundcloud::Browser`** (owner): a like, a follow, a playlist's edit, any new kind of change. SoundCloud's
  bot guard, DataDome, turns away every other client. On the computer `ChromeLike` sends it as Chrome would, with the
  cookie of the sign-in profile, renewed from each answer; on the phone, a WebView that nobody sees.
- **Reads stay on the plain client** (`reqwest`): the guard lets them through.
- **When the guard asks for a check, the user passes it**, in the sign-in browser or on the phone's full screen, then the change is
  sent again. Never by the program: no captcha solved, no fingerprint nor address changed to get through (owner).
- **A route that was refused is not tried again as it was**: each refusal can flag the session further. What was already refused, by
  whom and how, is in [ADR-0012](../adr/0012-soundcloud-changes-through-a-browser-seam.md).

## Apple Music

- **Opium talks to Apple as its web player does** (owner), through the private API and the developer token read from the player's own
  script. Refused: MusicKit, which plays through Apple's own renderer and hands Opium no sound to play.
- **When Apple moves its developer token, the error names the step that broke** (`crates/apple-music/src/auth.rs`), so that a report
  says what to fix.
- **At most one licence a second** (owner), for every caller of both apps, live stations included: the pace is held in one place,
  `last_licence`, and nothing asks for a licence around it. Ten licences in a second is what no browser does, and how
  Apple answers is not known.
- **On the computer, a song that the pointer only rests on asks for no licence** (owner): it is read as far as it can be without one, and asks once it is
  played (`Request::Play`). Checked by `a_song_only_pointed_at_asks_apple_for_no_licence`.
- **On the computer, a fetch that a newer one of its kind replaces is called off** (owner): the song to play by the next song to play, the song lined up by the
  next one lined up, never one by the other. A song lined up can become the one to play without being asked for again.
  Checked by `quick_skips_play_the_last_song_with_one_licence`.

## Services and hosts

- **Four sources**: Apple Music, SoundCloud, Navidrome or another OpenSubsonic server, and the device's files (owner). A service is a
  crate that implements `opium_core::Provider`, knows no other service, and is reviewed here: none comes through an extension.
  A new service, or a new host, is the owner's decision. Refused: YouTube Music, tried and removed, as a song took
  seconds to start.
- **Each can be turned off while staying signed in.** A service removed for good takes with it what it left on the user's devices.

## Accounts, while developing

- **Nothing changes a real account without the owner's go each time**, nor uses the owner's sign-ins: the list is in
  [`AGENTS.md`](../../AGENTS.md#never-on-your-own).

## Not built yet

- **Each service says what it offers in one record**, `Offers`, at Stage 5 ([ADR-0100](../adr/0100-the-record-of-what-a-service-offers.md)).
  Until then the apps match on the service's kind.
- **Reads are called off and changes finished**, each change noted on the disk before it is sent and never sent again by itself, at
  Stage 5 ([ADR-0097](../adr/0097-reads-called-off-changes-finished.md)).
- **When a service is tried again, and after how long**, is one rule for both apps at Stage 5
  ([ADR-0099](../adr/0099-the-rules-both-apps-share.md)). Until then each app keeps its own.
