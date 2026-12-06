# Install this community release

1. Download **Menyoo-DX12-v3.1.0-community.2-Windows-x64.zip** from
   [this fork's latest release](https://github.com/thyaguster/menyoo-dx12/releases/latest).
   Choose the Windows ZIP, not GitHub's automatic Source code download.
2. Extract the whole ZIP. Close the game, double-click **Install-Menyoo.cmd**,
   press **1**, and choose the folder containing the actual **larp.exe / darner.exe**
   (or your DirectX 12 game executable). For a launcher that starts a separate
   engine, install beside that engine executable.
3. Launch normally. Press **F7** or **RB + D-pad Left** to open Menyoo.

No Rust, Git, terminal commands or administrator installation are needed for
the prebuilt Windows package. It does not contain a game or runner engine.
The bundled trainer table targets **game build 1.0.2.1**; other builds need
their own matching table. Windows x64 is the supported release platform.

## Controls

- Main menu: **Favourites**, then **Search All Options**.
- Pages: **LB/RB**, **Q/E**, or **Page Up/Page Down**.
- Add/remove favourite: **X / Square** or **Home**.
- Cash: Player Options > Cash / Wallet & Bank. Use Add To Pocket for the
  cash carried by the character; check Last Request for the result.

## Existing installations

The installer preserves configuration, favourites and custom populated tables.
Missing cash-fix keys are added only when the table's hook/add-item offsets
match this release. Previous DLL/config/table files are backed up under
`menyooStuff/InstallerBackups/`. Only one DXGI proxy can occupy `dxgi.dll`;
existing third-party proxies follow upstream's `dxgi.dll.bak` chaining behavior.
Close the engine before upgrading. Keep a save backup before trainer testing.

Settings, favourites, logs and installer backups stay in `menyooStuff` beside
the selected engine. The installer stores its small folder list beside the
extracted release; it does not put runtime data in AppData.

## Remove or preview

**Uninstall-Menyoo.cmd** removes the proxy and restores a previous third-party
proxy when present. It keeps `menyooStuff`, including favourites and presets.
Installer option **2** opens a standalone menu preview without running a game.

## Scope and verification

This is a community fork with numbered pages, search, favourites and a credited
backport of upstream PR #7. The pocket-cash operation was confirmed locally on
Windows; transfers/removals/save persistence remain experimental.

The proxy now suppresses XInput D-pad, A/B/X and LB/RB menu controls, with
per-controller held-button release latches. This adapts the input portion of
upstream PR #6 to the numbered pages and favourites controls.

Direct SDL/HID controller paths that bypass the XInput hooks remain outside
this fix. Some unmodified runners may still send menu navigation to the game. This package does
not replace larp/CNF files or include a patched runner.

SHA256SUMS.txt verifies the downloads. SOURCE.zip contains matching source,
Cargo.lock and build instructions. Original upstream/license notices are
included. See BUILD-INFO.json for the source commit and binary/data hashes.
