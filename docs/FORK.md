# Integration fork

This community fork of [joeplenty/menyoo-dx12](https://github.com/joeplenty/menyoo-dx12)
combines these source changes:

- Numbered pages, global option search and persistent favourites: [upstream PR #15](https://github.com/joeplenty/menyoo-dx12/pull/15).
- Cash/bank targeting and transactions: a backport of [TrademarkPoIicy's PR #7](https://github.com/joeplenty/menyoo-dx12/pull/7), pinned to `e4c2d8216b181ae97dae0d2e2a2c2c9bab4e38d6` and adapted to v3.1.0.

The upstream UI PR remains separate from the money changes. See
[menu controls and storage](MENU_NAVIGATION.md) for pages/search/favourites.

## Cash/bank fix

The cash page separates Pocket Cash, Bank Accounts and Safe, and shows Last
Request status. Adds use the game's inventory transaction, then check the
intended balance. Transfers, removals and an optional No Cash Limits setting
are also included. These are experimental game-memory features; automated
build tests do not establish that every in-game transaction works correctly.

Locally confirmed on Windows on 6 December 2026: Add To Pocket increased
pocket cash while leaving the bank balance unchanged. Transfers, removals and
long-term save persistence have not been comprehensively tested. The combined
source passed all 107 workspace library tests with Rust 1.98.1 / Windows x64 MSVC.

The two optional keys below are documented in PR #7 for game build 1.0.2.1.
They remain zero in the example table. Users targeting that exact build can
add them to the globals section of their existing matching `rvas.json`:

```json
"inv_pay_currency": "0x2ee6090",
"current_character_idx": "0x98f78b4"
```

The cash fix also needs the existing matching inventory catalog and transaction
offsets. Missing catalog data uses the older best-guess selection path, so the
presence of the new menu alone does not establish that targeting is corrected.

## Input fixes

Community 2 adapts the input portion of [TrademarkPoIicy's PR #6](https://github.com/joeplenty/menyoo-dx12/pull/6)
(`a1c605ae9c92b66b994e74821970f0adb2018334`). The proxy's XInput path
suppresses Select/Back, favourites, paging and D-pad controls while the menu
is open. Buttons observed held by that filter stay suppressed after closing
until released. Each controller has its own latch, cleared on disconnection.
Y, Start/Back, stick clicks, sticks and triggers retain normal navigation-mode
behavior; modal text/keybind capture keeps its existing wider capture policy.

This does not hook SDL or direct HID controller polling and does not provide
host-side input isolation. The larp/CNF-specific bridge remains outside this
fork. PR #6's section-folder layout is not included.

## Scope

This branch contains Menyoo source and documentation. No game files, personal
runtime data, saves, larp/CNF source or host-side input bridge are included.
The host's existing input-backend behavior still applies.
