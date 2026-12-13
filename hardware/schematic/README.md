# Schematic Status

**KiCad capture: To Be Provided.**

The v2 circuit is fully specified at pin level, but the KiCad project has not yet been drawn.
Rather than publish a schematic that might disagree with the documentation, this folder
records the current state and the exact work that remains.

## What is available now

| Asset | Location | Contents |
|---|---|---|
| System architecture | [`docs/diagrams/fig_architecture.svg`](../../docs/diagrams/fig_architecture.svg) | Data path, control path, device references |
| Input / display chain | [`docs/diagrams/fig_input_chain.svg`](../../docs/diagrams/fig_input_chain.svg) | 74147 → 74LS04 → 7447 |
| Timing and control chain | [`docs/diagrams/fig_control_chain.svg`](../../docs/diagrams/fig_control_chain.svg) | 74LS20 → 74LS14 → 555 → 74LS393 → 74LS139 |
| Output stage | [`docs/diagrams/fig_output_stage.svg`](../../docs/diagrams/fig_output_stage.svg) | ULN2003A, relay, buzzer, LEDs |
| Power supply | [`docs/diagrams/fig_power.svg`](../../docs/diagrams/fig_power.svg) | 9 V → 7805 → 5 V |
| Timing diagram | [`docs/diagrams/fig_timing.svg`](../../docs/diagrams/fig_timing.svg) | One pulse per key press |
| Device pin tables | [`HARDWARE_DOCUMENTATION.md`](../../HARDWARE_DOCUMENTATION.md) | Every pin of every IC and its net |
| Net list | [`HARDWARE_DOCUMENTATION.md`](../../HARDWARE_DOCUMENTATION.md#8-net-list-principal-nets) | Source and destination of each net |

The pin tables and the net list together contain enough information to wire the board without
the KiCad file. They are the authoritative connection reference for this revision.

## What remains

1. Draw the schematic in KiCad 9 with one sheet per subsystem:
   - `power.kicad_sch` — input protection, 7805, decoupling
   - `input.kicad_sch` — keypad, 74147, 74LS04, 7447, display
   - `control.kicad_sch` — 74LS20, 74LS14, 555, 74LS393, 74LS139
   - `storage.kicad_sch` — 4 × 74LS173, DIP switches
   - `compare.kicad_sch` — 2 × 74LS688, 74LS00, 74LS08
   - `output.kicad_sch` — ULN2003A, relay, buzzer, LEDs
   - `door_lock.kicad_sch` — top sheet and hierarchy
2. Run ERC and clear every warning (unconnected pins must be marked no-connect, not left
   floating).
3. Assign footprints: DIP-14/16/20 sockets, axial resistors, radial capacitors, TO-220.
4. Export the schematic to PDF and place it here as `door_lock_schematic.pdf`.
5. Export a netlist and compare it against Section 8 of the hardware documentation.
6. Only after the schematic matches the net list should a PCB layout be started.

## Naming convention

| Prefix | Meaning |
|---|---|
| `U` | integrated circuit |
| `R` | resistor |
| `C` | capacitor |
| `D` | diode or LED |
| `K` | relay |
| `S` | switch or key |
| `SW` | DIP or power switch |
| `VR` | regulator |
| `BZ` | buzzer |
| `DS` | display |
| `J` | connector |
| `F` | fuse |

Nets use uppercase names; active-low nets start with `~` in the documentation and are written
with an overbar or a trailing `_N` in KiCad, depending on the label style chosen.

## Why the schematic is not included

Publishing an untested schematic as if it were the built circuit is the error this revision
exists to correct. The diagrams and tables here are consistent with each other and with the
report; the KiCad file will be added when it has been drawn and checked against them.
