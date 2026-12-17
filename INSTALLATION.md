# Installation and Assembly Guide

This guide takes the reader from a bag of components to a working lock, in the same order the
design was verified. Each stage ends with a check that must pass before the next stage is
started. Do not insert all ICs and power up at once: a wiring error is much easier to find one
block at a time.

**Estimated build time:** 6–10 hours over two or three sessions.

---

## 1. Before you begin

### 1.1 Skills assumed

- Reading a schematic and a pin table (both are in
  [`HARDWARE_DOCUMENTATION.md`](HARDWARE_DOCUMENTATION.md)).
- Soldering through-hole components, or confident breadboard construction.
- Using a multimeter for continuity and voltage.

### 1.2 Tools

| Tool | Purpose |
|---|---|
| Digital multimeter | Continuity, 5 V rail, logic levels |
| Soldering iron (25–30 W) and solder | Perfboard build |
| Desoldering pump / wick | Corrections |
| Side cutters, long-nose pliers | Lead trimming, bending |
| Wire strippers | 22 AWG hook-up wire |
| Breadboard and jumpers | Optional first prototype |
| Oscilloscope (optional but recommended) | Verify the 110 ms pulse and debounce |
| IC extractor | Safe removal from sockets |
| Heat-shrink tubing | Relay and mains-side insulation |

### 1.3 Safety

- The lock is intended for a **low-voltage DC strike** (5–12 V). If the strike is mains
  powered, the relay side must be installed by a qualified person and kept physically
  separated from the logic board.
- The 7805 dissipates about 1 W. Fit its heatsink before running the board for more than a
  minute.
- A 9 V battery is not suitable: the board draws about 0.3 A. Use a 9 V, 1 A adapter.
- Never connect the 9 V adapter with reversed polarity. The 1N4007 protects the board, but
  the diode will run hot if the fault persists.
- Work on a bench with the power unplugged whenever you change wiring.

### 1.4 Inventory check

Compare the delivered parts with
[`hardware/bom/BILL_OF_MATERIALS.xlsx`](hardware/bom/BILL_OF_MATERIALS.xlsx). The BOM lists
52 line items and 133 components. In particular, confirm:

- the display is **common anode** (5161AS or equivalent);
- the relay coil is **5 V**, not 12 V;
- the 74147 and 7447 are the TTL parts, not CMOS equivalents with a different pinout;
- you have four 74LS173 registers and two 74LS688 comparators.

---

## 2. Board preparation

1. Draw the IC positions on the perfboard from the layout sketch in
   [`hardware/schematic/`](hardware/schematic/), keeping the 555 away from the relay.
2. Fit the 17 IC sockets first and confirm with a continuity test that no two adjacent socket
   pins are shorted.
3. Run the +5 V and 0 V rails as two heavy wires (or a bus bar). Keep a single star point at
   the regulator output.
4. Fit one 100 nF capacitor per socket between VCC and GND, as close to the socket as
   possible.
5. Label the keypad leads before connecting them: KEY1 … KEY9.

> **Breadboard first.** If this is the first build, assemble the whole circuit on a breadboard
> before soldering. The 555 timing and the display polarity are the two areas most likely to
> need a change.

---

## 3. Stage-by-stage assembly

### Stage 1 — Power supply

Fit the barrel jack, fuse, reverse-polarity diode, switch, 7805, C1, C2, C3 and the heatsink.
Leave every IC out of its socket.

| Check | Expected |
|---|---|
| Input voltage at the jack | 9 V DC |
| Output of the 7805, no load | 5.00 V ± 0.10 V |
| Output with a 22 Ω 5 W dummy load (≈230 mA) | 4.90–5.10 V |
| Ripple at the output (scope) | < 100 mV |
| Regulator case temperature after 5 min at 230 mA | comfortably below 70 °C |

If the output is above 5.3 V, stop: the regulator is faulty or the ground lead is open.

### Stage 2 — Keypad and encoder

Fit U1 (74147) and the nine 10 kΩ pull-ups. Do not fit U2 yet.

| Check | Expected |
|---|---|
| Voltage on E1–E9 with no key pressed | 4.3–5.0 V |
| Voltage on E*n* with key *n* pressed | < 0.4 V |
| ~S3 ~S2 ~S1 ~S0, no key | 1 1 1 1 |
| ~S3 ~S2 ~S1 ~S0, key 5 | 1 0 1 0 |
| ~S3 ~S2 ~S1 ~S0, key 9 | 0 1 1 0 |

The full table is in Section 8.2 of the report. If a key produces a code for a different
digit, check the E-input pin assignment: the 74147 does not number its inputs in order.

### Stage 3 — Inverter and display

Fit U2 (74LS04), U3 (7447), the seven 330 Ω segment resistors and the display.

| Check | Expected |
|---|---|
| D3 D2 D1 D0, no key | 0 0 0 0 |
| D3 D2 D1 D0, key 7 | 0 1 1 1 |
| Display, no key | blank |
| Display, keys 1–9 | the matching digit, no missing segments |
| Segment current (one segment) | 6–9 mA |

If the display is blank on every key, check that pins 3 and 8 of the display go to +5 V and
that the display is common anode. If the digits are scrambled, swap the a–g wiring.

### Stage 4 — Key detection and one-shot

Fit U4 (74LS20), U5 (74LS14), U6 (555), R10–R12, C4–C6 and the 10 nF control capacitor on
pin 5.

| Check | Expected |
|---|---|
| KEY_ACT (U4 pin 6), idle | 0 V |
| KEY_ACT, any key held | 3.5–4.5 V |
| KEY_DB (U5 pin 4), idle / pressed | 0 V / 4.5 V |
| ~KEY_DB (U2 pin 10), idle / pressed | 4.5 V / 0 V |
| 555 output (pin 3) on one press | one 5 V pulse, ≈110 ms |
| 555 output while the key is held for 2 s | one pulse only, then low |
| 555 output on release | no second pulse |

If the pulse is much shorter than 100 ms, check C5 (it may be 100 nF instead of 1 µF). If the
output stays high, the trigger is being held low: verify C6 is not shorted and that the
differentiator is driven by ~KEY_DB, not KEY_DB.

### Stage 5 — Counter and register select

Fit U7 (74LS393) and U8 (74LS139).

| Check | Expected |
|---|---|
| After reset, ~SEL0 | 0 V |
| After one press, ~SEL1 | 0 V (others high) |
| After two presses, ~SEL2 | 0 V |
| After three presses, ~SEL3 | 0 V |
| After four presses, DONE (U7 pin 5) | 4.5 V |
| Fifth press | no change in select or DONE |
| ~SEL lines after reset | back to ~SEL0 low |

The counter advances on the **falling** edge of CLK_REG; the register loads on the rising
edge. If the select advances one digit too early, check that pin 1 of the 74LS393 is driven
by CLK_REG (not its inverse).

> **Note on pulse width.** Because the register loads at the start of the pulse and the
> counter counts at the end, a digit entered while a previous pulse is still running is
> ignored. Wait for the click to finish before pressing the next key. The maximum rate is
> about nine digits per second.

### Stage 6 — Register file

Fit U9–U12 (74LS173).

| Check | Expected |
|---|---|
| With no clock, Q outputs follow the last loaded digit | stable |
| Enter 1-2-3-4 | U9 = 0001, U10 = 0010, U11 = 0011, U12 = 0100 |
| Enter 9-5-1-7 | U9 = 1001, U10 = 0101, U11 = 0001, U12 = 0111 |
| Reset | all Q outputs 0000 |

Digit *n* must land in U*(8+n)*. If the digits appear shifted by one register, the counter is
advancing before the load — re-check the clock edge.

### Stage 7 — Password and comparators

Fit the four DIP switches, the sixteen 10 kΩ pull-downs, U13 and U14 (74LS688).

| Check | Expected |
|---|---|
| Set the password to 1-2-3-4 and enter 1-2-3-4 | ~EQ12 = 0 V, ~EQ34 = 0 V |
| Change the fourth digit only | ~EQ34 = high (≈4.5 V) |
| Change the first digit only | ~EQ12 = high |
| ~G pins 1 | 0 V |

The comparator outputs are open-collector. Measure them with the 74LS00 fitted; with no
pull-up and no load, a floating output reads an undefined voltage.

### Stage 8 — Match logic and driver

Fit U15 (74LS00), U16 (74LS08) and U17 (ULN2003A). Leave the relay, buzzer and LEDs
disconnected for the first test.

| Check | Expected |
|---|---|
| Correct code, DONE high | MATCH_OK = 4.5 V, WRONG = 0 V |
| Wrong code, DONE high | MATCH_OK = 0 V, WRONG = 4.5 V |
| One pair equal, one pair wrong | MATCH = 0 V, MATCH_OK = 0 V (must not unlock) |
| During entry (DONE low) | MATCH_OK = 0 V, WRONG = 0 V |
| Fifth press after a wrong code | WRONG stays high until reset |

### Stage 9 — Output loads

Fit the relay, D2, the buzzer, R20–R22 and the three LEDs. Test the relay with a dummy load
(a 12 V lamp) before connecting a door strike.

| Check | Expected |
|---|---|
| Correct code | relay clicks, green LED on, buzzer silent |
| Wrong code | relay released, red LED and buzzer on |
| Reset during alarm | relay released, buzzer and red LED off |
| Relay coil voltage, energised | 4.5–5.0 V |
| Relay release after reset | within 20 ms |

If the relay chatters, check the 1N4007 orientation (cathode to +5 V) and the ULN2003A COM
pin (pin 9) connection.

---

## 4. Power-up sequence (repeatable)

1. Set the power switch off, connect the 9 V adapter.
2. Switch on; the power LED should light.
3. Press RESET.
4. Enter the password; the relay should click and the green LED should light.
5. Press RESET; the relay should release.
6. Enter a wrong code; the buzzer and red LED should operate.
7. Press RESET to silence the alarm.

If any step fails, use the troubleshooting table rather than changing several things at once.

---

## 5. Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| No 5 V | Blown fuse, reversed adapter, 7805 dead | Input at jack, diode orientation, regulator |
| 5 V present, no display | Common-cathode display fitted | Display part number; pins 3/8 to +5 V |
| Display shows 8 on every key | 7447 A–D inputs floating or ~LT/~BI miswired | Pins 3 and 5 to +5 V; pin 4 to KEY_ACT (U4 pin 6); D0–D3 continuity |
| Wrong digit for every key | Encoder outputs not inverted | U2 between U1 and U3 |
| Several digits per press | No debounce / trigger held low | C4, C6, 555 pin 2 |
| Pulse much shorter than 110 ms | Wrong C5 | C5 = 1 µF |
| Fourth digit does not unlock | DONE not reaching the AND gate | U7 pin 5 to U16 pin 5 |
| Digits stored in the wrong register | Counter edge or select wiring | CLK_REG to U7 pin 1; ~SEL0–3 to U9–U12 |
| Relay clicks on every key | MATCH_OK not qualified by DONE | U16 pin 5 |
| Relay chatters or driver heats | Missing flyback diode | D2 across coil, cathode to +5 V |
| Buzzer sounds continuously | Wrong code latched | Press RESET; check WRONG logic |
| Keypad works only when touched | Floating encoder input | 10 kΩ pull-up on that line |
| 7805 very hot | No heatsink, or a short on the 5 V rail | Current draw, heatsink |

---

## 6. Setting and changing the password

The password is the 16-bit value on SW1–SW4, one 4-way switch per digit, most significant bit
first. A closed switch is a logic 1.

Example — password **3-7-1-9**:

| Digit | Binary | Switch setting (MSB → LSB) |
|---|---|---|
| 3 | 0011 | off off on on |
| 7 | 0111 | off on on on |
| 1 | 0001 | off off off on |
| 9 | 1001 | on off off on |

Because the encoder cannot produce `0`, avoid setting a digit to `0000` in the password: it
can never be matched. Also avoid `1111` (15), which is outside the keypad range.

Change the password with the power off, then press RESET and test the new code before closing
the enclosure.

---

## 7. Enclosure and door wiring

1. Mount the display and keypad on the front panel; keep the keypad ribbon away from the
   relay.
2. Bring the strike wires through a separate gland and keep them at least 10 mm from the
   logic wiring.
3. Use the relay **NO** contact for a fail-secure strike (locked when unpowered).
4. Fit a strain relief on the 9 V cable.
5. Label the enclosure with the project title and a warning that the code is set internally.

---

## 8. Handover checklist

- [ ] 5 V rail measured and recorded
- [ ] All nine keys produce the correct digit
- [ ] One pulse per press, width recorded
- [ ] Four digits stored in the correct registers
- [ ] Correct code operates the relay
- [ ] Wrong code operates the buzzer and red LED
- [ ] Reset clears the code and the alarm
- [ ] BOM filled in with actual prices
- [ ] Test results recorded in [`testing/results/`](testing/results/)
- [ ] Photographs of the assembled board added to [`images/hardware/`](images/hardware/)
