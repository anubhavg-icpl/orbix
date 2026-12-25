# Commands

Generated from the built binary's help. Do not edit by hand.
Run `just docs` to refresh it and `just docs-check` to check it.

[Start here](../README.md) for a short tour.

## oc

```text
oc - run programs and coding agents in terminals that stay alive

Usage: oc <command> [options]
       oc               pick a terminal and attach (new… on top)

Terminals
  run <cmd|template> [task]   run it and wait like a shell (--bg: don't wait)
  ls                          list live terminals (--all: finished too)
                              --table prints a table even when piped
  get <t>                     show one terminal
  attach [t]                  put this terminal on it (ctrl+\ detaches)
  read <t>                    print its screen and history
  kill <t>                    end its program
  rm <t>                      remove a finished terminal
  label <t> k=v...            set labels
  keep <t> [--off]            recover lost terminals in place (also run --keep)
                              signal death recovers too; streams end on loss, reattach

Talk to programs
  send <t> <text>             paste text and press enter
  keys <t> <keys...>          press keys: enter, esc, up, ctrl+c
  interrupt <t>               press the stop key, report what happened
  wait <t>                    wait until it stops working (--output X: until it prints X,
                              --children: your helpers). Use it instead of sleep.
  put <t> <file>              send a file beside it, print where it landed

Machines
  machine add|ls|login|update|rename|rm   machines over SSH or a command
                              (--via 'fly ssh console -a x --pty=false -C')

No terminal
  stream --on m <cmd>         pipe bytes through an Orbix Network command
  forward m <port|here:there> forward a loopback port over Orbix Network
  exec [--on m] <cmd>         run it, print exactly what it wrote, exit with its code
                              (-i: feed it what is piped in)
  file read|write|edit [--on m] <path>
                              a file here or there: print it, write what is piped
                              in, or replace exact text (--old X --new Y)

More
  templates                   list templates
  events                      follow changes live
  server start|stop|status|restart
                              stop parks kept terminals; next start resumes them or opens shells
  update [--version X|--from <file>]   latest release, at least X, or a build
  connect                     the API over stdin/stdout (ssh box oc connect)
  schema                      the API as JSON Schema, for app builders

<t> is an address like t7 or t1b, or a name. In a terminal, attach, read, get,
kill, rm, wait and interrupt pick one when it's left out.
Options: --json (default when piped; run and read print text), -V --version,
--licenses (what oc includes, and their licenses).
Per command: oc <command> --help
Settings: ~/.config/orbix-core/config.toml. notes = false: oc types nothing
on its own (no notes to parent agents, no <oc> tags on messages).
shell = ["nu"] overrides the shell for new terminals and keep recovery.
draft_wait = 60: seconds a draft holds sends and notes after your last key;
0 keeps only the quiet pause. Changes apply to the next delivery.

Examples
  oc run --on vps "cd app && npm test"     like ssh, in a terminal that stays
  oc run --bg claude                       Claude Code in a new terminal
  oc attach t3                             take it over
  oc run reviewer "review src/x.rs"        a template with a task

Agent? Run: oc --skill
```

## oc attach

```text
Put this terminal on a core terminal (detach: ctrl+\)

Usage: oc attach [OPTIONS] [TERMINAL]

Arguments:
  [TERMINAL]  The terminal: `t7`, a name, or `machine/t7`

Options:
      --json               JSON output even in a terminal
      --observe            Watch only: never type or resize
      --history <HISTORY>  Scrollback lines to show first (main screen only) [default: 0]
  -h, --help               Print help
```

## oc connect

```text
Speak the protocol over stdin/stdout (`ssh box oc connect`)

Usage: oc connect [OPTIONS]

Options:
      --json               JSON output even in a terminal
      --session <SESSION>  The oc session to reach, like OC_SESSION (one command that reads the same in sh, cmd and PowerShell)
  -h, --help               Print help
```

## oc events

```text
Follow fact changes as they happen (one JSON line each when piped)

Usage: oc events [OPTIONS]

Options:
      --json                       JSON output even in a terminal
      --terminal <TERMINAL>        Only this terminal
      --children-of <CHILDREN_OF>  Only children of this terminal
      --label <K=V>                Only terminals carrying all of these labels (repeatable)
      --doc <NAME>                 Documents by name (repeatable); a name ending in `*` is a prefix. Naming narrows, so documents alone hear only them — name a terminal for both
  -h, --help                       Print help
```

## oc exec

```text
Run one program without a terminal, here or on a machine: exactly what it wrote, and its exit code

Usage: oc exec [OPTIONS] <ARGV>...

Arguments:
  <ARGV>...  Program and arguments, run as given (no shell)

Options:
      --json               JSON output even in a terminal
      --on <MACHINE>       Run it on another machine (see `oc machine ls`)
      --cwd <CWD>          Working directory (default: where oc runs; through the API, the core's; with --on, that machine's home)
      --env <K=V>          Set on top of the core's environment, key=value (repeatable)
      --timeout <TIMEOUT>  Seconds before it and everything it started are ended (default 60, at most 600)
  -i, --stdin              Feed what is piped into oc to its stdin
  -h, --help               Print help
```

## oc file

```text
Read, write or edit a file here or on a machine: an agent's hands there

Usage: oc file [OPTIONS] <COMMAND>

Commands:
  read   Print a text file, or lines of it (--offset, --limit)
  write  Write what is piped in as the file, making missing folders
  edit   Replace exact text found once (--old X --new Y, repeatable); all or none
  help   Print this message or the help of the given subcommand(s)

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc file edit

```text
Replace exact text found once (--old X --new Y, repeatable); all or none

Usage: oc file edit [OPTIONS] --old <OLD> --new <NEW> <PATH>

Arguments:
  <PATH>  The file: absolute, or from `cwd`

Options:
      --json          JSON output even in a terminal
      --on <MACHINE>  On another machine (see `oc machine ls`)
      --cwd <CWD>     Where a relative path starts (default: where oc runs; through the API, the core's; with --on, that machine's home)
      --old <OLD>     Exact text found once in the file (repeatable, paired with --new in order)
      --new <NEW>     What replaces it
  -h, --help          Print help
```

## oc file read

```text
Print a text file, or lines of it (--offset, --limit)

Usage: oc file read [OPTIONS] <PATH>

Arguments:
  <PATH>  The file: absolute, or from `cwd`

Options:
      --json             JSON output even in a terminal
      --on <MACHINE>     On another machine (see `oc machine ls`)
      --cwd <CWD>        Where a relative path starts (default: where oc runs; through the API, the core's; with --on, that machine's home)
      --offset <OFFSET>  The first line to give, from 1
      --limit <LIMIT>    At most this many lines (default: all, up to 8 MB)
  -h, --help             Print help
```

## oc file write

```text
Write what is piped in as the file, making missing folders

Usage: oc file write [OPTIONS] <PATH>

Arguments:
  <PATH>  The file: absolute, or from `cwd`

Options:
      --json          JSON output even in a terminal
      --on <MACHINE>  On another machine (see `oc machine ls`)
      --cwd <CWD>     Where a relative path starts (default: where oc runs; through the API, the core's; with --on, that machine's home)
  -h, --help          Print help
```

## oc forward

```text
Forward a local loopback port to an Orbix Network machine

Usage: oc forward [OPTIONS] <MACHINE> <PORT|LOCAL:REMOTE>

Arguments:
  <MACHINE>            Orbix Network machine serving the remote port
  <PORT|LOCAL:REMOTE>  One port for both ends, or separate local and remote ports

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc get

```text
Show one terminal

Usage: oc get [OPTIONS] [TERMINAL]

Arguments:
  [TERMINAL]  The terminal: `t7`, a name, or `machine/t7`

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc interrupt

```text
Press the stop key and report what happened

Usage: oc interrupt [OPTIONS] [TERMINAL]

Arguments:
  [TERMINAL]  The terminal: `t7`, a name, or `machine/t7`

Options:
      --json               JSON output even in a terminal
      --timeout <TIMEOUT>  Seconds to watch for an effect (default 10)
  -h, --help               Print help
```

## oc keep

```text
Keep a live terminal after loss (--off disables)

Usage: oc keep [OPTIONS] <TERMINAL>

Arguments:
  <TERMINAL>  The terminal: `t7`, a name, or `machine/t7`

Options:
      --json  JSON output even in a terminal
      --off   Keep this live terminal after loss. Existing streams end with the loss reason; reattach after `restarted`
  -h, --help  Print help
```

## oc keys

```text
Press named keys (enter, esc, up, ctrl+c, alt+x, f5, a...)

Usage: oc keys [OPTIONS] <TERMINAL> <KEYS>...

Arguments:
  <TERMINAL>  The terminal: `t7`, a name, or `machine/t7`
  <KEYS>...   Key names: enter, esc, tab, up, ctrl+c, alt+x, f5, a, ...

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc kill

```text
End a terminal's program (hangup, then escalate)

Usage: oc kill [OPTIONS] [TERMINAL]

Arguments:
  [TERMINAL]  The terminal: `t7`, a name, or `machine/t7`

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc label

```text
Set labels (key=value; key= removes)

Usage: oc label [OPTIONS] <TERMINAL> <K=V>...

Arguments:
  <TERMINAL>  The terminal: `t7`, a name, or `machine/t7`
  <K=V>...    Labels to set, key=value; `key=` removes one

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc ls

```text
List live terminals

Usage: oc ls [OPTIONS]

Options:
      --all           Include finished terminals
      --json          JSON output even in a terminal
      --on <MACHINE>  List terminals on another machine (see `oc machine ls`)
      --label <K=V>   Only terminals carrying all of these labels (repeatable)
      --table         Print a table even when output is piped
  -h, --help          Print help
```

## oc machine

```text
Other machines

Usage: oc machine [OPTIONS] <COMMAND>

Commands:
  add     Add a machine you reach with ssh: oc machine add vps
  ls      List machines
  login   Log in again (a password or code) after the machine says it needs one. On Windows: reconnect once its SSH keys work
  update  Copy this oc there and restart oc there (its terminals keep running)
  rename  Give a machine a new name here
  rm      Forget a machine
  help    Print this message or the help of the given subcommand(s)

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc machine add

```text
Add a machine you reach with ssh: oc machine add vps

Usage: oc machine add [OPTIONS] [TARGET]

Arguments:
  [TARGET]  How ssh reaches it: `vps`, `can@10.0.0.7`, `can@10.0.0.7:2222`, a Host from ~/.ssh/config

Options:
      --json               JSON output even in a terminal
      --via <COMMAND>      Reach it with this command instead of ssh: it is given a shell line to run there as its last argument, like ssh (`ssh -p 2222 -i key user@ip`, `fly ssh console -a app --pty=false -C`). It must pass bytes both ways untouched and ask nothing. Needs --name. On Windows, a program and its arguments (CommandLineToArgvW split, no shell), with the remote line appended as one argument, no console window; Unix stays an sh line. WSL: --via 'wsl.exe -d Ubuntu -e sh -c' --name wsl
      --hidden             Hide from interactive pickers and client sidebars (e.g. short-lived sandboxes). oc treats it like any other machine; remove it with `oc machine rm`
      --install            Copy this oc there when it has none or one too old, without asking (for scripts; in a terminal you are asked)
      --name <NAME>        What to call it here (default: the target's host)
      --session <SESSION>  The oc session on that machine (default: its default)
  -h, --help               Print help
```

## oc machine login

```text
Log in again (a password or code) after the machine says it needs one. On Windows: reconnect once its SSH keys work

Usage: oc machine login [OPTIONS] <MACHINE>

Arguments:
  <MACHINE>  The machine's name

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc machine ls

```text
List machines

Usage: oc machine ls [OPTIONS]

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc machine rename

```text
Give a machine a new name here

Usage: oc machine rename [OPTIONS] <MACHINE> <NEW_NAME>

Arguments:
  <MACHINE>   The machine's name now
  <NEW_NAME>  Its new name. Addresses with the old one stop working

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc machine rm

```text
Forget a machine

Usage: oc machine rm [OPTIONS] <MACHINE>

Arguments:
  <MACHINE>  The machine's name

Options:
      --json  JSON output even in a terminal
      --ssh   Remove only the SSH entry, even when a network device has the same name
  -h, --help  Print help
```

## oc machine update

```text
Copy this oc there and restart oc there (its terminals keep running)

Usage: oc machine update [OPTIONS] <MACHINE>

Arguments:
  <MACHINE>  The machine's name

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc put

```text
Send a local file beside a terminal (on its machine); prints where it landed

Usage: oc put [OPTIONS] <TERMINAL> <FILE>

Arguments:
  <TERMINAL>  The terminal: `t7`, a name, or `machine/t7`
  <FILE>      The file's name, kept so `.png` stays `.png` (CLI: the local file to send)

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc read

```text
Print a terminal's screen and history

Usage: oc read [OPTIONS] [TERMINAL]

Arguments:
  [TERMINAL]  The terminal: `t7`, a name, or `machine/t7`

Options:
      --json           JSON output even in a terminal
      --lines <LINES>  Lines of history above the screen [default: 0]
  -h, --help           Print help
```

## oc rm

```text
Remove a finished terminal

Usage: oc rm [OPTIONS] [TERMINAL]

Arguments:
  [TERMINAL]  The terminal: `t7`, a name, or `machine/t7`

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc run

```text
Start a program, or a template by name with its task: oc run reviewer "review src/x.rs"

Usage: oc run [OPTIONS] [ARGV]...

Arguments:
  [ARGV]...  Program and arguments, or a template name and its task. With neither argv nor line: that machine's own shell

Options:
      --json               JSON output even in a terminal
      --name <NAME>        Name, unique among live terminals: 1-32 of a-z 0-9 - _ 
      --cwd <CWD>          Working directory (default: where oc runs; through the API, the core's; with --on, that machine's home)
      --on <MACHINE>       Run it on another machine (see `oc machine ls`); its address is `machine/t7`
      --label <K=V>        Labels, key=value (repeatable)
      --parent <PARENT>    Parent terminal (default: the terminal it is started from)
      --no-parent          No parent, even when started from a terminal
      --no-notify          Don't type notes about it into its parent
      --outlive-parent     Keep it running when its parent's program ends (by default it ends too)
      --rm                 Remove it right after it exits (once a waiting parent has the exit code)
      --keep               Recover a lost terminal in place using its OSC 7577 resume command, if available, or a shell
      --bg                 Start it and come back at once (a server, several workers)
      --timeout <TIMEOUT>  Seconds before a wait checks in, leaving it running (default: config `wait_timeout`, else 180)
  -h, --help               Print help
```

## oc schema

```text
Every API method with its JSON Schema, for app builders

Usage: oc schema [OPTIONS]

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc send

```text
Paste text into a terminal and press Enter (waits for a person's unfinished draft)

Usage: oc send [OPTIONS] <TERMINAL> <TEXT>

Arguments:
  <TERMINAL>  The terminal: `t7`, a name, or `machine/t7`
  <TEXT>      Pasted, then submitted with Enter

Options:
      --force              Type even if the program is blocked (it may answer its dialog)
      --json               JSON output even in a terminal
      --if <STATUS>        Only type if the status is exactly this [possible values: idle, working]
      --wait               Then wait for the turn this send started
      --timeout <TIMEOUT>  With wait: seconds before it checks in (default: config, else 180)
  -h, --help               Print help
```

## oc server

```text
Start, stop or inspect the core

Usage: oc server [OPTIONS] <COMMAND>

Commands:
  start    Start a stopped core using this shell's environment
  stop     
  status   
  restart  Restart the core with its existing environment. Running programs stay alive
  help     Print this message or the help of the given subcommand(s)

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc server restart

```text
Restart the core with its existing environment. Running programs stay alive.

If the core is stopped, it starts with the platform's default environment. Use --fresh to take this shell's environment.

Usage: oc server restart [OPTIONS]

Options:
      --fresh
          Take this shell's environment for new terminals; run from a terminal outside Orbix

      --json
          JSON output even in a terminal

  -h, --help
          Print help (see a summary with '-h')
```

## oc server start

```text
Start a stopped core using this shell's environment

Usage: oc server start [OPTIONS]

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc server status

```text
Usage: oc server status [OPTIONS]

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc server stop

```text
Usage: oc server stop [OPTIONS]

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc stream

```text
Stream binary stdin, stdout and stderr through Orbix Network

Usage: oc stream [OPTIONS] --on <MACHINE> <ARGV>...

Arguments:
  <ARGV>...  Program and arguments, or one quoted shell line

Options:
      --json          JSON output even in a terminal
      --on <MACHINE>  Orbix Network machine to run on
      --cwd <CWD>     Directory on that machine (defaults to its home)
  -h, --help          Print help
```

## oc templates

```text
Templates you can run by name (~/.config/orbix-core/templates)

Usage: oc templates [OPTIONS]

Options:
      --json  JSON output even in a terminal
  -h, --help  Print help
```

## oc update

```text
Swap this oc for another build and restart (terminals keep running)

Usage: oc update [OPTIONS]

Options:
      --from <FILE>      An orbix-core binary to use (default: download the latest release from the service `ORBIX_RELEASES_URL` names)
      --json             JSON output even in a terminal
      --version <X.Y.Z>  At least this release (`0.1.4`): nothing changes when this oc is already that or newer
      --force            Allow an older version (saved state only moves forward), or a release of another protocol generation
  -h, --help             Print help
```

## oc wait

```text
Wait for your children (--children any) or one terminal; a message to you also ends it

Usage: oc wait [OPTIONS] [TERMINAL]

Arguments:
  [TERMINAL]
          The terminal; with `children`, whose children (default: the caller)

Options:
      --children <CHILDREN>
          Wait on children. Use all until none is working, or any for news or a message to you.
          
          `all`: until none of the children is working (one that hasn't reported yet counts as working). `any`: the parent's unseen news (a turn ended, it blocked, it hit an error, it exited), else the next child to stop working. For the parent itself, a message typed into it while it worked also ends the wait (reason `message`). With no news, message, or working child, `any` returns immediately. A child with a sent launch task counts as working until its turn advances past delivery, or it reports done, blocked, error, or exits. Startup idle does not complete that task in either mode. Without a launch task, idle still counts as stopped.
          
          [possible values: any, all]

      --json
          JSON output even in a terminal

      --output <OUTPUT>
          For programs, not agents: end when output printed after the wait started contains this text (plain text, escape sequences stripped). Blocked, error or exit end it too

      --timeout <TIMEOUT>
          Seconds before it checks in (default: config `wait_timeout`, else 180)

  -h, --help
          Print help (see a summary with '-h')
```
