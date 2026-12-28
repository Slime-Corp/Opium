# Secrets and privacy

Concerns: `crates/browser-signin`, `crates/logging`, `crates/lyrics`, `crates/navidrome`, `crates/connect`,
`crates/services/src/sign_outs.rs`, `crates/downloads/src/keyring.rs`, `crates/desktop/src/backend.rs`,
`crates/desktop/src/backend`, `crates/desktop/src/exit.rs`, `crates/desktop/src/log.rs`,
`crates/desktop/src/settings.rs`, `crates/app-desktop/src/app.rs`, `crates/app-desktop/src/main.rs`,
`crates/apple-music/src/auth.rs`, `crates/apple-music/src/signin.rs`, `crates/soundcloud/src/signin.rs`,
`crates/soundcloud/src/reach.rs`, `crates/opium-ffi/src/lib.rs`,
`android/app/src/main/AndroidManifest.xml`, `android/app/src/main/java/io/github/honeyslatt/opium/data`,
`android/app/src/main/java/io/github/honeyslatt/opium/ui/connect`

Where Opium keeps what opens its user's accounts, and who may hear what. The files and their owners are in the
[architecture](../ARCHITECTURE.md#the-files-opium-keeps).

## Where secrets are kept

- **Tokens stand in files the user alone can read** (owner): mode `0600` in a folder of mode `0700`, written aside then
  renamed, through `desktop::backend::write_private`. So do the sign-in browsers' profiles, the settings, the
  history, the session and the shared state, those made earlier included. Checked by
  `a_secret_is_written_for_the_user_alone_and_whole`.
- **The key that seals downloads is never in a file** (owner): on the computer it is one item of the system's keyring,
  "Opium downloads" (`downloads::keyring`). Every run in the owner's session shares that item, so no test or agent
  changes or deletes it: every download would be lost.
- **The phone's sign-ins and its downloads' key are in its vault** (owner), sealed with a key of the Android Keystore
  (`Vault.kt`). Android's backups and transfers take nothing of the app.
- **Navidrome's password is used, never kept** (owner), in no file, setting nor log. It serves at sign-in, to make the
  salted token and to open a session on Navidrome's own API, and again when that session lapses, typed again. The
  salted token signs in as well as the password does: it is a secret like the others.
- **The user signs in in their own Chromium-family browser, on a profile of Opium's own** (owner), and the cookies are read over
  `--remote-debugging-pipe`: any program of the machine could connect to a debugging port. The profile stays
  between sign-ins, to renew a token without typing. Refused: reading Chromium's cookie store, whose format moves,
  and a token pasted by the user. The phone signs in in a WebView.

## Where secrets never go

- **Never printed, logged, put in an error, nor in an address that is kept or shown.** An address in an error loses its
  query; SoundCloud's signed addresses are not repeated at all. A Navidrome cover's address is kept unsigned, and
  signed only as it is fetched. A type that holds a secret does not print it through `Debug`.
- **The log's filter is the second guard, not the first** (`crates/logging/src/clean.rs`): a crate says no secret, then
  every line goes through it. Only Opium's own crates are logged, as nobody checked what the libraries say.
  Titles, folders, devices' names and the server's address stay in the log (owner): Opium never sends it, and the user
  reads it before sharing it.
- **Apple's token goes to Apple's hosts only**: a redirect elsewhere is refused, not followed. Checked by
  `a_redirect_off_apples_hosts_is_not_followed`.
- **A Navidrome address that holds a user or a password is refused.** One typed without a scheme is reached over HTTPS,
  unless its host is the machine itself or on the local network (a private IPv4 address, a link-local or unique local
  IPv6 one, a name in `.local`), then over HTTP. A scheme typed is always followed (owner). Checked by the tests of
  `crates/navidrome/src/address.rs`.
- **No core dump** (owner): `keep_core_dumps_off` runs first in `main`, before any secret is in memory, because a dump holds
  the tokens, the key and decrypted sound. `OPIUM_CORE_DUMPS=1` allows one, on a throwaway profile only. A crash may
  still leave the environment in the system's journal: never put a secret in Opium's environment.

## A sign-out is final

- **Nothing started before a sign-out takes effect after it.** Work notes each service's count of sign-outs as it starts
  (a `Fence`, in `services::SignOuts`), and checks it under the count's lock before each effect: a service
  installed, a token, credentials or a cache written, a reply sent, a subscription confirmed. Turning a service off is not a
  sign-out, and counts nothing. A Kotlin callback under that lock never calls `Session`, which would wait for itself.
- **Signing out deletes the tokens, the browser's profile and the library kept from the account.** No copy of a file that
  holds a sign-in is ever made, or it would outlive the sign-out.

## Who hears of the user

- **No telemetry, no account of Opium's, not even an anonymous count** (owner). The log and `exit.log` stay on the machine
  until the user sends them.
- **Of the lyrics sites, LRCLIB alone is on unless the user turns others on** (owner; the setting `lyrics_on`): each site
  asked learns every song looked up, and NetEase and KuGou are in China. No test holds this default.
- **Opium Connect listens only to devices paired with a code** (owner), and pairing happens on the local network only. All
  that follows the greeting is encrypted. A device paired is introduced to the user's others, and a device forgotten
  is forgotten on all of them, with those it introduced, but not one that the user paired with the code. How is in [ADR-0076](../adr/0076-opium-connect-at-home-and-away.md),
  [ADR-0077](../adr/0077-a-forgotten-device-and-those-it-introduced.md),
  [ADR-0090](../adr/0090-connects-versions.md) and
  [ADR-0091](../adr/0091-how-the-news-of-a-forgotten-device-travels.md), which still rule.
- **A new host that the app talks to waits for the owner**, and stays off until the user turns it on. Only the user's own
  services, LRCLIB, and iroh's relays and address lookup are reached without asking.

## Not built yet

- **Every token of the computer moves to the system's keyring** at Stage 2, with a migration and a fallback where no
  keyring answers. Until then the files above hold.
- **An account ends at its sign-out**, at Stage 5: it owns its tasks and its files, and one place drops what comes
  after ([ADR-0096](../adr/0096-an-account-ends-at-its-sign-out.md)). Until then the count and its `Fence` hold.
- **Away from home, iroh is bound only while a paired device has an iroh id** (owner), at Stage 5. Until then it is always
  bound, and reaches n0's servers with nothing paired.
