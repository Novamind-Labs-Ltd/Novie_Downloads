# Claude Team Seats — DEV connector

Current version: **0.1.1** (NOV-6941).

The connector reads Claude Team seat capacity and every member page after the
user starts a sync in Novie. Version 0.1.1 fixes member identity parsing when an
avatar button precedes the separate name and email fields. The previous layout
remains supported. Site access and extension permissions are unchanged.

## Download and update

Download [the 0.1.1 DEV release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/dev-claude-team-seat-sync-v0.1.1).
The version directory also retains the ZIP, SHA256 checksum and source provenance.

For an existing unpacked installation, replace the files in its original folder,
open chrome://extensions (or edge://extensions), and select Reload on the
Novie Claude Team Seats card. Then refresh the Novie page and start the sync again.
A successful preview still requires explicit user confirmation before saving.

This is a DEV unpacked-extension distribution, not a browser-store release.
Users sign in on Claude itself; the connector does not collect session tokens.
Desktop appcasts and update channels are separate from this connector.

## Archives

- [0.1.1](0.1.1/) — fixes avatar-button member parsing.
- [0.1.0](0.1.0/) — initial manual seat connector.
