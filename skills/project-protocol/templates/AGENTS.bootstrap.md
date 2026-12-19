<!-- project-protocol:start -->
## Project Protocol

Use project-protocol for durable work and execution handoffs. Read the manifest and
project background first, continue the Thread that carries the goal, and read the
latest one or two units. Ordinary queries write nothing. Keep protocol records in
`.project` and results in purpose-named engineering paths; link maintained work and
the user-facing index rather than repeating live progress here.

Project manifest: `<path>`                 <!-- required -->
Project background: `<path>`               <!-- required -->
User-facing entry (index): `<path>`        <!-- required; an index, not a report -->
Instance version: declared in `<manifest path>`
Deterministic checks: `<path to scripts/protocol_check.py, if available>`
Extensions: off unless the user enables one or the manifest sets `rules.<name>.enabled: true`
<!-- project-protocol:end -->
