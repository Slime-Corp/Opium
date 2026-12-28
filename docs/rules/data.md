# The user's settings and data

Concerns: `crates/opium-core/src/files.rs`, `crates/opium-core/src/kept.rs`, `crates/opium-core/src/kept`,
`crates/synced`, `crates/downloads/src/store.rs`, `crates/desktop/src/settings.rs`, `crates/desktop/src/cache.rs`,
`crates/desktop/src/instance.rs`, `crates/desktop/src/folders.rs`, `crates/connect/src/store.rs`,
`crates/local/src/added.rs`, `crates/local/src/tag_writes.rs`, `crates/apple-music/src/seen.rs`,
`crates/opium-ffi/src/lists.rs`, `crates/opium-ffi/src/lib.rs`, `crates/app-desktop/src/main.rs`, `crates/*/formats`,
`android/app/src/main/java/io/github/honeyslatt/opium/data`

Each file, its owner and its version are in the [architecture](../ARCHITECTURE.md#the-files-opium-keeps).

## Writing a file

- **A kept file is written whole or not at all**, aside then renamed, through `opium_core::files::write_whole`. One that
  says its version and is neither a cache nor a sign-in goes through `opium_core::kept::write`, which copies an older
  version aside first and never writes over a newer one.
- **A file that does not read is put aside and said in the log, never written over**: `<name>.bad`,
  `manifest.corrupt.json` for the downloads. Not a sign-in, which is asked for again and never
  copied, nor a cache. One that cannot even be moved aside is left alone while the app runs.
- **A song's tags are written on a copy**, one write at a time: the computer renames it over the file; the phone keeps the
  original aside until the write is whole, and puts it back if it was cut short.
- **One instance on a profile** (owner): `main` takes a lock in the config folder before it reads anything, and holds it until
  the process ends. Two would each rewrite whole files from their own copy; the owner lost data so. If the lock
  cannot be taken, the app says why and exits. Refused: the media controls' name alone, which races.

## Versions

- **Every structured file says its version, as its first key** (owner); without one it is at version 1. Exempt: a raw
  value, the vault, Android's preferences, themes, pictures, `exit.log`. One that must change shape takes a new name.
- **A version goes up only when an older build would get the file wrong** (owner): a field changes meaning or shape, goes away,
  or is added to an object closed to additions. Any other addition leaves it: an older build keeps what it does not
  know and writes it back, through the types of `opium_core::kept`. Row by row:
  [ADR-0088](../adr/0088-what-an-older-opium-keeps-and-going-back-to-it.md), which still rules.
- **Three objects are closed to additions**: a stamp (`at`, `device`), a song taken out of a playlist (`removed`), a
  playlist deleted (`deleted`). What is to be said of a change goes beside its stamp.
- **A new field of the shared state carries its own stamp** (`Latest`), or devices that do not know it can only choose a value by
  an arbitrary rule. A new part as a whole is kept by an older build, but neither merged nor sent on.
- **A profile from a newer Opium is refused before anything in it is written** (owner). The message names the file, and says to
  update or put the copies back; the window never opens, the phone's app stops. Refused: opening without saving.
- **Before a file is converted, its old bytes are copied beside it** (owner), `<name>.v<version>`, for the user alone. No copy, no
  write; if the write fails, the copy goes. A sign-in gets no copy.
- **Opium deletes these copies, and the `<name>.bad` ones, only when the user clears the list that they hold** (owner). Saving an
  empty list where nothing was read is no clear.
- **A cache at another version is thrown away** (owner). What cannot be read again from its source is no cache.
- **Names in files are spelt out in the code**, not a type's debug form. Each version ever written stays in its
  crate's `formats/`, and the tests that read them are never loosened.
- **No code reads the old "Music" names** (owner): folders, network, bus or keyring. Nothing was released under them.

## Settings

- **Never edit `settings.toml` while Opium runs, nor without a backup**: the app rewrites it whole from memory. Replace a key,
  never add a second: a duplicate once lost the owner's settings
  ([details](../../CONTRIBUTING.md#settings-care)).
- **A key or a value this build does not know is written back unchanged**, until the user changes that setting.

## What the devices share

- **Merging ignores order and repetition**: two devices that meet end up alike, whatever was changed where, in whatever
  order and however often heard. A change to the shared state extends `crates/synced/src/tests.rs`.
- **A deletion is final** (owner): a playlist deleted, or an entry taken out of one, never comes back; a cleared history takes
  every earlier play with it, on every device.
- **Old plays are seeded only on a true first run**, with no `shared.json` at all, below every real play. A `shared.json` that
  does not read is no first run: it would push every other device's plays out.
- **A playlist's id from another device is 1 to 64 lowercase hexadecimal digits**, or the playlist is left out: it names a
  cover's file.
- **The rest of the merge**, by kind of data, and its messages: [ADR-0079](../adr/0079-the-shared-state-merged-and-sent-in-parts.md), which still rules.

## The downloads' list

- **A manifest that does not read is put aside, and its songs are never swept.** Those whose sealed file is there return to
  the list at the next opening; the subscriptions' confirmations do not, as a sign-out may have ended them.
- **A sealed file that no song names is swept only when the manifest was read whole**, in a folder where no other one was
  ever found: none put aside, no older copy put back. A song swept is lost.
- **One store at a time holds the folder**, in any process. Sealing is in [the rules on DRM](drm.md).

## Tests

- **A test writes only in a folder of its own under `std::env::temp_dir()`**, never in a real profile.

## Not built yet

- **Every play is kept and shared**, not the latest 100 songs only, at Stage 7. Once `shared.json` or `playlists.json` goes up a
  version, clearing the history must clean its copies without losing the rest ([debt](../debt.md)).
- **An export and an import of Opium's playlists and history** (owner), without any secret, at Stage 2, on the phone at Stage 3
  ([ADR-0054](../adr/0054-a-minimal-export-at-the-first-release.md)).
