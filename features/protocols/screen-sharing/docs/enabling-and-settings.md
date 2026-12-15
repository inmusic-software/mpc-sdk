# Enabling screen sharing and its settings

On the MPC, screen sharing is the **Remote Screen** preference.

Everything here is done on the MPC itself. A client cannot switch Remote Screen on, or change
these settings, over the network.

## Settings

All settings are in **Preferences > Enhancements**. The Remote Screen settings below the first
two are hidden until **Remote Screen** is on.

| Setting | Type | Default | Effect |
|---|---|---|---|
| Enable Enhancements | checkbox | off | Master switch for every Enhancement. Remote Screen only runs while this and **Remote Screen** are both on. |
| Remote Screen | checkbox | off | Starts the server. Switching it on shows a dialog with the MPC's IPv4 addresses and the password. |
| Password | text | generated | The shared secret a client needs. See below. |
| Allow Remote Control | checkbox | on | When off, the MPC ignores all touch, mouse and key events from the client. The client can still watch. |
| Refresh Speed | `High` / `Low` | `High` | How often the MPC redraws its screen for the client: about 15 times a second (`High`) or about twice a second (`Low`). |
| Share Audio | checkbox | off | Offers the MPC's main output to the client. The client must also switch audio on. |

The settings are saved and restored when the MPC restarts, so a unit left with Remote Screen on
starts sharing again after power-up.

Changing **Password** or **Share Audio** restarts the server, which disconnects the client. A
client should reconnect. Changing **Allow Remote Control** or **Refresh Speed** takes effect
without a restart.

## The password

- When Remote Screen is first switched on and no password is set, the MPC generates one: 8
  characters from `ABCDEFGHJKMNPQRSTUVWXYZ23456789` (no `0`, `O`, `1`, `I` or `L`).
- The password is kept in the MPC's settings, so it stays the same until the user changes it.
- The user can type a different password.
- If the user clears the password, the server accepts clients **without authentication**. The
  server says so in its first message (see `Hello.flags` in
  [wire-protocol.md](wire-protocol.md#login)).

## What the server looks like on the network

| Property | Value |
|---|---|
| Transport | TCP |
| Port | 7447 |
| Listens on | All of the MPC's network interfaces |
| Simultaneous clients | 1. A second client that logs in while one is connected is refused. |
| Server name (sent in `ServerInit`) | `MPC` |
| Discovery | None found. The address is shown on the MPC when Remote Screen is switched on. |

The IP address dialog lists IPv4 addresses only, and shows "(not connected to a network)" if the
MPC has none.

## What is shared

- **Picture:** the MPC's touch user interface, drawn the right way up at its own size. The
  default size is 1280 × 800 pixels; a client must take the actual size from `ServerInit`, and
  must cope with a new `ServerInit` if it changes.
- **Pixel format:** 32 bits per pixel, bytes in memory order blue, green, red, unused.
- **Audio (optional):** a copy of the main output, at the MPC's own sample rate.
- **Input (optional):** see [input-and-audio.md](input-and-audio.md).

While no client is connected the MPC does no drawing, compression or audio work for this
feature. While a client is connected, sharing uses processing power on the MPC, which can cause
audio dropouts on a heavily loaded project. `Low` refresh speed reduces that cost.

At either refresh speed, a client receives everything that changed since the last update it was
sent, merged into one update. Nothing is skipped; changes just arrive later.

## Security

- The picture, audio and input are **not encrypted**. Anyone who can capture traffic on the
  network can see the screen after a client has logged in.
- The password itself never crosses the network: login is a challenge and response, and the
  client also checks that the server knows the password.
- Anyone on the network with the password can see everything on the screen, including project
  and file names, hear the output if **Share Audio** is on, and operate the MPC if
  **Allow Remote Control** is on.
- Use it only on a trusted network, and keep a password set.
