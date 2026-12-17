# Test Plan

**4-Digit Digital Door Lock — design revision v2**

Fifteen tests verify the lock from the supply rail to the door output. They are written to be
executed in order after the corresponding assembly stage in
[`INSTALLATION.md`](../INSTALLATION.md). Tests T01–T08 can be run during assembly; T09–T15 are
system tests.

Expected values are **design values** derived from the datasheets and the circuit analysis.
The measured column is intentionally empty: this revision has not been built, so no result is
reported.

**Instruments:** digital multimeter (0.1 % on DC volts), regulated 9 V supply or 9 V/1 A
adapter, oscilloscope with a ×10 probe (T06, T07, T14), stopwatch or scope for delay.

**Recording:** copy [`results/RESULTS_TEMPLATE.md`](results/RESULTS_TEMPLATE.md) and fill one
row per test. Attach oscilloscope captures to `results/` with the test ID in the filename.

---

## 1. Test matrix

| ID | Test | Setup | Pass criterion | Measured | Status |
|---|---|---|---|---|---|
| T01 | 5 V rail, no load | All ICs removed, power on | 5.00 V ± 0.25 V | — | To Be Provided |
| T02 | 5 V rail, full load | All ICs fitted, idle | 5.00 V ± 0.25 V, ripple < 100 mV | — | To Be Provided |
| T03 | Idle display | Power on, no key, after reset | Display blank | — | To Be Provided |
| T04 | Key-to-digit mapping | Press keys 1–9 one at a time | Correct digit for every key | — | To Be Provided |
| T05 | Encoder and inverter | Probe D3–D0 for each key | BCD value equals the key | — | To Be Provided |
| T06 | One-shot width | Scope on U6 pin 3, one press | One pulse, 99–121 ms | — | To Be Provided |
| T07 | Hold key for 2 s | Scope on U6 pin 3 | Exactly one pulse; no retrigger | — | To Be Provided |
| T08 | Register allocation | Enter 1-2-3-4, probe U9–U12 Q outputs | Digit *n* in U*(8+n)* | — | To Be Provided |
| T09 | Correct code | Enter the DIP password | Relay energised, green LED on | — | To Be Provided |
| T10 | Wrong fourth digit | Correct first three, wrong fourth | No relay; buzzer and red LED on | — | To Be Provided |
| T11 | Wrong first digit | Wrong first digit, correct rest | No relay; buzzer and red LED on | — | To Be Provided |
| T12 | Fifth press | Enter four digits, then a fifth key | Stored code unchanged, no reload | — | To Be Provided |
| T13 | Reset during alarm | Trigger alarm, press RESET | Alarm off, registers cleared | — | To Be Provided |
| T14 | Relay release time | Scope on coil, press RESET | Contact releases within 20 ms | — | To Be Provided |
| T15 | Supply current | Ammeter in the 9 V line, idle and active | 0.25–0.40 A at 5 V equivalent | — | To Be Provided |

---

## 2. Test procedures

### T01 — 5 V rail, no load

Remove every IC. Connect the 9 V adapter through a 0.5 A fuse. Measure at the 7805 output and
at the far end of the 5 V rail.

- Pass: 4.75–5.25 V at both points.
- Record the exact values and the ambient temperature.

### T02 — 5 V rail, full load

Fit all ICs, leave the relay and buzzer disconnected, press RESET. Measure the rail and the
ripple with the scope (AC coupling, 20 MHz bandwidth limit).

- Pass: 4.75–5.25 V, ripple < 100 mV peak-to-peak.

### T03 — Idle display

With no key pressed, the 74147 outputs 1111 and the inverter outputs 0000. KEY_ACT is low, so
the 7447 ~BI input (pin 4) is low and the display is blanked. A `0` would otherwise be shown.

- Pass: no segment lit.
- If a digit is shown, check that ~BI (pin 4) is driven by KEY_ACT and that the keypad
  pull-ups are fitted.

### T04 — Key-to-digit mapping

Press each key for about 0.5 s, releasing fully between presses. Record the displayed digit.

- Pass: 1→1, 2→2, … 9→9.
- A key that shows the digit of a higher-numbered key indicates a stuck input on that higher
  line.

### T05 — Encoder and inverter

Probe D3, D2, D1, D0 (U2 pins 8, 6, 4, 2) for each key and record the four bits.

- Pass: the binary value equals the key number (1 = 0001 … 9 = 1001).

### T06 — One-shot width

Trigger the scope on the falling edge of the 555 output (U6 pin 3), single sweep, and press
one key. Measure the pulse width at 0.5 × VCC.

- Pass: 99–121 ms (nominal 110 ms, ±10 % for component tolerance).
- Record the actual value and the C5 tolerance.

### T07 — Hold key for 2 s

Hold one key closed for 2 s, then release. Capture the 555 output.

- Pass: exactly one pulse per press. No pulse on release.
- If a second pulse appears on release, the differentiator is passing the rising edge; check
  C6 and the diode clamp.

### T08 — Register allocation

Reset, enter 1-2-3-4, then probe Q3–Q0 of U9, U10, U11, U12.

- Pass: 0001, 0010, 0011, 0100 respectively.
- Repeat with 9-5-1-7: 1001, 0101, 0001, 0111.

### T09 — Correct code

Set the DIP password (for example 1-2-3-4), reset, and enter it.

- Pass: relay operates within 200 ms of the fourth key, green LED on, buzzer silent.
- Record the delay from the fourth key press to the relay click.

### T10 — Wrong fourth digit

Enter the correct first three digits and a wrong fourth.

- Pass: relay does not operate; red LED and buzzer on; state holds until RESET.

### T11 — Wrong first digit

Enter a wrong first digit followed by the correct last three. Pair 1 is unequal and pair 2 is
equal, which is the partial-match case that a direct NAND of the two ~EQ outputs would get
wrong.

- Pass: relay does not operate; alarm on after the fourth digit; MATCH stays low and ~MATCH
  stays high.

### T12 — Fifth press

Enter the correct four digits (relay operates), then press one more key without resetting.

- Pass: stored code unchanged, relay state unchanged, counter does not advance.
- The display may show the new digit; this is expected because the display is not latched.

### T13 — Reset during alarm

With the alarm active, press RESET.

- Pass: buzzer and red LED off, all register outputs 0000, ~SEL0 low.

### T14 — Relay release time

With the relay energised, press RESET and capture the coil voltage and a contact channel.

- Pass: contact opens within 20 ms of the reset edge (mechanical release plus diode decay).

### T15 — Supply current

Measure the current in the 9 V line at idle, during entry, and with the relay and buzzer
active. Convert to the 5 V side using the measured input voltage.

- Pass: 0.25–0.40 A at 5 V, consistent with the 0.307 A design estimate.
- Investigate any value above 0.45 A: a stuck output or a wiring short will show up here
  before it damages a device.

---

## 3. Acceptance

The design is accepted for the report when:

1. T01–T14 pass with recorded values.
2. T15 is within the stated range or the deviation is explained.
3. Photographs of the board and oscilloscope captures are filed under
   [`results/`](results/).
4. Any change made during debugging is reflected back into the schematic, the BOM and this
   test plan.

| Role | Name | Signature | Date |
|---|---|---|---|
| Tested by | Madan Singh | | |
| Verified by | Prof. (Dr.) Vikas Rathi | | |
