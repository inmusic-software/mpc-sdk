# The Lua environment

What a controller script can rely on in the Lua interpreter MPC runs it in. Describes MPC
3.11; subject to change.

## Interpreter

| | |
| --- | --- |
| Language | Lua **5.4** (5.4.7 in MPC 3.11) |
| Number model | Standard Lua 5.4: separate integer and float subtypes. `/` always produces a float; use `//` or `math.floor` when an integer is required. |
| Instances | **One** interpreter, shared by every controller script, official and user. |
| Thread | MPC's main (user-interface) thread. See [Threading and timing](script-lifecycle.md#threading-and-timing). |

## Standard libraries

| Library | Available | Notes |
| --- | --- | --- |
| base (`print`, `pairs`, `ipairs`, `type`, `tostring`, `tonumber`, `pcall`, `error`, `assert`, `select`, `setmetatable`, ...) | yes | |
| `string` | yes | Includes `string.char`, `string.byte`, `string.pack`, `string.format`. |
| `table` | yes | |
| `math` | yes | |
| `package` (`require`) | yes | See [Modules](#modules). |
| `debug` | yes | |
| `io` | **no** | No file access through the standard library. |
| `os` | **no** | No clock, date, environment or process functions. Use `<deviceName>.timer.Now()` for timing. |
| `coroutine` | **no** | |
| `utf8` | **no** | |

## Globals provided by MPC

| Global | What it is |
| --- | --- |
| `mpc` | The application namespace. See the [interface reference](api-reference.md). |
| `<deviceName>` | One table per loaded script, named after its `.lua` file. Created by MPC *before* the script runs; add your callbacks to it, do not replace it. |
| `console` | `console.log(...)`, `console.warn(...)`, `console.error(...)`: each concatenates its arguments (which must be strings or numbers) into one message. See [Output and debugging](#output-and-debugging). |
| `JSON` | A JSON library: `JSON.encode(value)` (also available as `JSON.stringify`) and `JSON.decode(string)`. |
| `GetScript`, `default_error_handler` | Internal helpers. Do not call or redefine them. |

## The shared global environment

Because all scripts share one interpreter, they also share one set of global variables:

- A global variable or function defined by one script is visible to, and can be overwritten by,
  every other script. **Declare everything `local`.** The only global a script should touch is its
  own device table.
- Do not assign to `mpc`, `console`, `JSON`, another device's table, or any standard library
  table.
- A script's top-level `local` variables are private to it and live for as long as the script
  stays loaded, across device disconnection and reconnection.
- A script could call into another device's table, but which other scripts are present is not
  something to depend on.

## Modules

- `require` first looks in a small set of modules built into MPC. In MPC 3.11 these are
  `json-ordered` (already loaded as the global `JSON`), `OrderedTable` and `json`.
- MPC does not add the script's own directory to the module search path, so `require` cannot be
  used to split a controller script across several `.lua` files. **Keep each controller script in a
  single file.**
- Likewise, do not depend on `dofile`, `loadfile` or `package.path`: relative paths are not
  resolved against the script's directory, and the directory layout differs per platform.

## Values crossing the interface

| Interface type | Lua type | Notes |
| --- | --- | --- |
| boolean | `boolean` | |
| integer | integer `number` | Enumerations are exposed as integers (or, where stated, strings). Pass a whole number; a float with a fractional part may be rejected. |
| number | float `number` | Most continuous parameters are normalised to 0.0-1.0. |
| string | `string` | Sysex data is a string of raw bytes. |
| array | `table` | One-based Lua sequence. |

Property objects (`.value`, `:listen`, `:listenOldNew`, `:stopListening`) exist for boolean,
integer, number and string values.

Listener rules:

- A listener is identified by the id string given to `listen` / `listenOldNew`. Each property
  holds **one listener per id**: listening again with the same id on the same property replaces
  the previous listener, whichever of `listen` or `listenOldNew` registered it.
- `stopListening(id)` removes it; calling it when nothing is registered under that id is harmless.
- Use an id unique to your script (the device name is the convention), so that scripts listening
  to the same property do not replace each other's listeners.
- Listeners are not called at registration time.

## Output and debugging

There is no interactive debugger and no scripting console.

| Mechanism | Where it goes |
| --- | --- |
| `mpc.ui.ShowTUIFeedback("text")` | A transient message on MPC's screen. The most practical way to trace a script, and it works on standalone. |
| `mpc.ui.popups.ShowInfoPopup(title, content, url)` | A popup with an OK button. |
| MIDI sent to the device or to a virtual MIDI port | Watch it with a MIDI monitor. |
| `print(...)` | The MPC process's standard output. |
| Lua errors | The MPC process's standard output and standard error ([details](script-lifecycle.md#errors)). An error while loading a script appears as `error: <message>`; an error inside a callback as `lua call failed: <deviceName>.<function> : <message>`, followed by a traceback. |
| `console.log` / `console.warn` / `console.error`, and `Help()` | Nothing visible. In MPC 3.11 their output is discarded when they are called from a controller script. |

To see standard output and standard error:

- **macOS:** start MPC from Terminal, by running the program inside the application bundle.
- **Windows:** the output is not normally visible.
- **Standalone:** switch on **Enable Enhancements** and the **Developer Panel** enhancement in
  **Preferences > Enhancements**, open Developer Mode from the mode menu, and use its journal
  view. Its shell, or SSH, can also run `journalctl -f`.

## Checking a script before loading it

MPC reports syntax errors only on its standard output, so check syntax first with a stock Lua 5.4
toolchain:

```sh
luac5.4 -p myController.lua     # or: luac -p myController.lua
```

This checks syntax only; it cannot check your use of the MPC interface.
