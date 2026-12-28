# Protected songs

Concerns: `crates/widevine`, `crates/cenc`, `crates/downloads`, `crates/connect/src/lend.rs`,
`crates/desktop/src/backend/downloading.rs`, `crates/opium-ffi/src/downloading.rs`,
`crates/apple-music/src/playback.rs`, `crates/apple-music/src/radio.rs`, `crates/apple-music/examples`,
`crates/soundcloud/src/stream.rs`, `crates/soundcloud/examples`, `crates/player`,
`android/app/src/main/java/io/github/honeyslatt/opium/playback`,
`android/app/src/main/java/io/github/honeyslatt/opium/data/Downloads.kt`

Apple Music's songs and SoundCloud's encrypted ones come through Widevine, Google's protection. Opium does what the user's licence
allows, and nothing more. A *CDM* is the module that decrypts them. `crates/cenc` and `crates/widevine` were
written in a clean room, never from Kopuz's code: [the rule](services.md#what-is-known-of-a-service).

## The CDM

- **The CDM is the user's browser's, never shipped** (owner): `widevine::find_cdm` takes the highest version it finds, `WIDEVINE_CDM`
  names another. Its licence forbids shipping it, and so does the GPL. The phone uses its own through MediaDrm, and there
  the crate is a stub.
- **No other CDM and no other keys** (owner): no software CDM of Opium's own, no key extracted from a device.
- **Sessions are temporary and nothing of them persists**: no distinctive identifier, no persistent state, no storage given
  to the CDM, no licence kept. One is asked for each time a song is opened. Checked by `crates/widevine/src/tests/host.rs`.
- **One thread owns the CDM**, `cdm`: it makes every call, receives every callback and fires the timers; everything else sends it
  requests. Refused: a lock for each call, whose callbacks invite deadlocks and which fires no timer. The logic stays in Rust; the C++
  layer only passes calls on.
- **Tests never load the real CDM**: a fake one stands in. A run that loads the owner's needs their go.

## What a licence allows

- **The licence is the ceiling** (owner): from Apple, AAC at 256 kbps and Spatial Audio in its binaural rendering. Lossless is
  protected by FairPlay, and Apple refuses Widevine its key: do not look for a way.
- **The CDM's pace and its output rules are accepted**: a protected song downloads no faster than the CDM decrypts. Refused: a
  faked clock, several CDMs at once.
- **How often Apple's licences are asked for, and when,** is in [the rules on the services](services.md#apple-music).

## Decrypted sound

- **No decrypted song at rest** (owner): on the disk it is sealed, or it is not there. A sealed file is never rewritten in the clear, and
  Opium leaves no core dump, which would hold the sound ([why](secrets.md#where-secrets-never-go)).
- **The decoded sound is never captured** (owner), not even for a test or a measure: a protected song is judged by the signal path and
  PipeWire's graph.
- **Three developer examples do write decrypted sound to a file** (`am fetch`, `am live`, `sc fetch`), against this rule: the owner keeps
  them until Stage 2. Never run them on your own, never copy what they do.

## Songs kept offline

- **Every download is sealed with the app's key**, protected or not: AES-256-GCM in chunks of `CHUNK` bytes, the last one sealed as the
  last, so that a file cut short does not read as whole. It plays only in Opium, on the device that holds the key. The key's
  place is in [the rules on secrets](secrets.md#where-secrets-are-kept).
- **A protected song plays only within 30 days of its service's last confirmed subscription** (owner; `PROTECTED_FOR`). An ended
  subscription or a sign-out makes it `Expired` at once: it no longer opens, and is not deleted. A song that came without
  protection always plays.
- **Apple's subscription is asked for at each connection; SoundCloud's counts as confirmed while signed in.** One service's confirmation
  never serves another's songs.
- **The 30 days count the clock's forward motion, not its date** (owner): a clock set back adds nothing and brings nothing back; one set
  forward counts, which is the safe side. The clock is read at each start, confirmation, download and song opened to play. Refused: a
  timer, which would wake Opium at rest, and the service's own time, known only online.
- **The phone borrows its protected downloads from the paired computer** (`connect::lend`), which decrypts them and lends them over an
  encrypted connection of their own; the phone seals what comes. Apple and SoundCloud refuse the phone an offline licence.
- **Downloads are asked for by hand** (owner): Opium never downloads a song to keep unasked.

## Not built yet

- **A protected download is tied to the account that made it**: `Expired` under another, never deleted (owner, 2026-11-11), at
  Stage 2. Until then it plays under any account of its service.
- **A paused song's session closes after some minutes** (owner), and opens again with a new licence when it resumes; the decrypt thread then
  waits without a timeout, at Stage 5 ([ADR-0041](../adr/0041-a-paused-protected-songs-session-closes-after-a-long-pause.md)). Until
  then the session stays open while paused.
- **Whether a protected song may go to a UPnP renderer**, where it leaves the app decrypted, is decided at Stage 8. Until then it never does.
- **What a public release exposes of all this** is the owner's decision, at Stage 2.
