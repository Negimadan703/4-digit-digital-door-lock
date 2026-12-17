# Hardware Documentation

**4-Digit Digital Door Lock — design revision v2**

This document is the assembly reference for the circuit described in
[`PROJECT_REPORT.pdf`](PROJECT_REPORT.pdf). It lists every device, its pin assignment, the
net each pin connects to, the power budget, the timing calculations, and the rules that must
be followed when the board is built.

All pin numbers were taken from the manufacturer datasheets listed at the end of this
document. Logic levels are 5 V TTL unless stated otherwise. Active-low signals carry a
leading tilde (`~S0`, `~SEL0`, `~EQ12`).

> **Status.** The following are design data, not measurements: the power budget, the
> regulator dissipation, and the timing values. Assembly and measurement are marked
> **To Be Provided**.

---

## 1. Supply and power budget

### 1.1 Rail

| Item | Value |
|---|---|
| Input | 9 V DC, centre positive, ≥ 1 A |
| Protection | 1N4007 in series with the input (reverse polarity) |
| Regulator | L7805CV, TO-220, on a heatsink |
| Output | 5.0 V ± 0.25 V, ≥ 500 mA |
| Bulk input capacitor | C1 = 100 µF / 25 V |
| Output bulk capacitor | C3 = 10 µF / 16 V |
| Output bypass | C2 = 100 nF |
| Decoupling | 100 nF at every IC, pins 7/8/14/16 as applicable |

### 1.2 Current estimate

| Load | Current |
|---|---|
| 17 logic ICs (typical datasheet values) | 156 mA |
| 7-segment display, 7 segments at ≈8 mA | 63 mA |
| Relay coil, 5 V / 125 Ω | 40 mA |
| Active buzzer | 30 mA |
| 2 status LEDs at ≈9 mA | 18 mA |
| **Total** | **≈307 mA** |

### 1.3 Regulator dissipation

With the series diode, the regulator input is about 8.2 V.

```
P = (V_in − V_out) × I = (8.2 − 5.0) × 0.307 ≈ 1.0 W
```

A TO-220 without a heatsink has a junction-to-ambient resistance of roughly 60 °C/W, so a
1 W load would raise the junction by about 60 °C — too much for a closed enclosure. Fit a
clip-on heatsink of ≤ 20 °C/W. This is a calculation from the datasheet, not a measurement.

---

## 2. Device list and pin assignments

### 2.1 U1 — 74147, 10-line to 4-line priority encoder (DIP-16)

| Pin | Name | Connection |
|---|---|---|
| 1 | E4 | KEY4 |
| 2 | E5 | KEY5 |
| 3 | E6 | KEY6 |
| 4 | E7 | KEY7 |
| 5 | E8 | KEY8 |
| 6 | ~S2 | ~S2 to U2 pin 5 |
| 7 | ~S1 | ~S1 to U2 pin 3 |
| 8 | GND | 0 V |
| 9 | ~S0 | ~S0 to U2 pin 1 |
| 10 | E9 | KEY9 |
| 11 | E1 | KEY1 |
| 12 | E2 | KEY2 |
| 13 | E3 | KEY3 |
| 14 | ~S3 | ~S3 to U2 pin 9 |
| 15 | NC | — |
| 16 | VCC | +5 V |

Each E input has a 10 kΩ pull-up to +5 V and a momentary switch to 0 V. Idle = all high.

### 2.2 U2 — 74LS04, hex inverter (DIP-14)

| Pin | Name | Connection |
|---|---|---|
| 1 | 1A | ~S0 (U1 pin 9) |
| 2 | 1Y | D0 bus |
| 3 | 2A | ~S1 (U1 pin 7) |
| 4 | 2Y | D1 bus |
| 5 | 3A | ~S2 (U1 pin 6) |
| 6 | 3Y | D2 bus |
| 7 | GND | 0 V |
| 8 | 4Y | D3 bus |
| 9 | 4A | ~S3 (U1 pin 14) |
| 10 | 5Y | ~KEY_DB to differentiator |
| 11 | 5A | KEY_DB (U5 pin 4) |
| 12 | 6Y | ~DONE to U16 pin 4 |
| 13 | 6A | DONE (U7 pin 5) |
| 14 | VCC | +5 V |

### 2.3 U3 — 7447, BCD to 7-segment decoder (DIP-16)

| Pin | Name | Connection |
|---|---|---|
| 1 | B | D1 bus |
| 2 | C | D2 bus |
| 3 | ~LT | +5 V (lamp test off) |
| 4 | ~BI | KEY_ACT (U4 pin 6); display enabled while a key is held, blank at idle |
| 5 | ~RBI | +5 V (ripple blanking off) |
| 6 | D | D3 bus |
| 7 | A | D0 bus |
| 8 | GND | 0 V |
| 9 | ~e | R17 → display e |
| 10 | ~d | R16 → display d |
| 11 | ~c | R15 → display c |
| 12 | ~b | R14 → display b |
| 13 | ~a | R13 → display a |
| 14 | ~g | R19 → display g |
| 15 | ~f | R18 → display f |
| 16 | VCC | +5 V |

### 2.4 U4 — 74LS20, dual 4-input NAND (DIP-14)

| Pin | Name | Connection |
|---|---|---|
| 1 | 1A | ~S0 |
| 2 | 1B | ~S1 |
| 3 | NC | — |
| 4 | 1C | ~S2 |
| 5 | 1D | ~S3 |
| 6 | 1Y | KEY_ACT to R10 |
| 7 | GND | 0 V |
| 8 | 2Y | not connected |
| 9, 10, 12, 13 | 2A–2D | +5 V (gate unused, inputs defined) |
| 11 | NC | — |
| 14 | VCC | +5 V |

Idle: ~S = 1111 → 1Y = 0. Any key: at least one input low → 1Y = 1.

### 2.5 U5 — 74LS14, hex Schmitt-trigger inverter (DIP-14)

| Pin | Name | Connection |
|---|---|---|
| 1 | 1A | RC node (R10/C4) |
| 2 | 1Y | to 2A (pin 3) |
| 3 | 2A | from 1Y (pin 2) |
| 4 | 2Y | KEY_DB to U2 pin 11 |
| 5, 9, 11, 13 | 3A–6A | 0 V (unused inputs defined) |
| 6, 8, 10, 12 | 3Y–6Y | not connected |
| 7 | GND | 0 V |
| 14 | VCC | +5 V |

Gates 1 and 2 are cascaded to form a non-inverting Schmitt buffer: the RC node rises slowly on
a key press, gate 1 switches at its positive threshold and gate 2 restores the polarity, so
KEY_DB is high while the key is held. The second gate also squares up the slow RC edge.

### 2.6 U6 — NE555 timer (DIP-8), monostable

| Pin | Name | Connection |
|---|---|---|
| 1 | GND | 0 V |
| 2 | TRIG | C6/R12 differentiator node |
| 3 | Q | ONE_SHOT to U16 pin 1 |
| 4 | RESET | +5 V (never reset during operation) |
| 5 | CV | 10 nF to 0 V (recommended) |
| 6 | THR | C5/R11 timing node |
| 7 | DIS | C5/R11 timing node |
| 8 | VCC | +5 V |

Timing: R11 = 100 kΩ from +5 V to pin 7, C5 = 1 µF from pins 6/7 to 0 V.
`T = 1.1 × R11 × C5 = 1.1 × 100 kΩ × 1 µF ≈ 110 ms`.

The 10 nF control-voltage capacitor is an addition to the original design; it is required for
stable operation and must be fitted close to pin 5.

### 2.7 U7 — 74LS393, dual 4-bit counter (DIP-14)

| Pin | Name | Connection |
|---|---|---|
| 1 | 1CP | CLK_REG (falling edge counts) |
| 2 | 1MR | RESET |
| 3 | 1Q0 | CNT_Q0 to U8 pin 2 |
| 4 | 1Q1 | CNT_Q1 to U8 pin 3 |
| 5 | 1Q2 | DONE to U2 pin 13 and U16 |
| 6 | 1Q3 | not connected |
| 7 | GND | 0 V |
| 8–11 | 2Q3–2Q0 | not connected |
| 12 | 2MR | 0 V |
| 13 | 2CP | 0 V |
| 14 | VCC | +5 V |

> **Clock polarity.** The 74LS393 counts on the **falling** edge of 1CP, while the 74LS173
> loads on the **rising** edge of CP. Both devices share CLK_REG: the rising edge at the start
> of the 555 pulse loads the selected register, and the falling edge at the end of the pulse
> advances the counter. The load therefore always precedes the counter increment. If a
> different counter or register is substituted, verify its active edge before wiring; this is
> the one place in the design where an edge mismatch silently loses a digit.

### 2.8 U8 — 74LS139, dual 2-to-4 decoder (DIP-16)

| Pin | Name | Connection |
|---|---|---|
| 1 | 1~E | 0 V (decoder 1 enabled) |
| 2 | 1A0 | CNT_Q0 |
| 3 | 1A1 | CNT_Q1 |
| 4 | 1Y0 | ~SEL0 to U9 E1/E2 |
| 5 | 1Y1 | ~SEL1 to U10 E1/E2 |
| 6 | 1Y2 | ~SEL2 to U11 E1/E2 |
| 7 | 1Y3 | ~SEL3 to U12 E1/E2 |
| 8 | GND | 0 V |
| 9–12 | 2Y3–2Y0 | not connected |
| 13, 14 | 2A1, 2A0 | 0 V |
| 15 | 2~E | +5 V (decoder 2 disabled) |
| 16 | VCC | +5 V |

### 2.9 U9–U12 — 74LS173, 4-bit register (DIP-16, four devices)

Pin assignment is identical for all four; only the select line differs.

| Pin | Name | Connection |
|---|---|---|
| 1 | OE1 | 0 V (output enabled) |
| 2 | OE2 | 0 V (output enabled) |
| 3 | Q0 | code bit 0 to comparator |
| 4 | Q1 | code bit 1 |
| 5 | Q2 | code bit 2 |
| 6 | Q3 | code bit 3 |
| 7 | CP | CLK_REG |
| 8 | GND | 0 V |
| 9 | E1 | ~SEL*n* |
| 10 | E2 | ~SEL*n* (tied to pin 9) |
| 11 | D3 | D3 bus |
| 12 | D2 | D2 bus |
| 13 | D1 | D1 bus |
| 14 | D0 | D0 bus |
| 15 | MR | RESET (active high, asynchronous) |
| 16 | VCC | +5 V |

| Device | Digit | Select |
|---|---|---|
| U9 | digit 1 | ~SEL0 |
| U10 | digit 2 | ~SEL1 |
| U11 | digit 3 | ~SEL2 |
| U12 | digit 4 | ~SEL3 |

The load enable is active low: a register captures the bus on the rising edge of CP only when
its E1 and E2 are both low. Since only one ~SEL line is low at a time, exactly one register
loads per clock.

### 2.10 U13–U14 — 74LS688, 8-bit identity comparator (DIP-20, two devices)

| Pin | Name | Connection (U13) | Connection (U14) |
|---|---|---|---|
| 1 | ~G | 0 V (enabled) | 0 V (enabled) |
| 2 | P0 | U9 Q0 | U11 Q0 |
| 3 | R0 | SW1 bit 0 | SW3 bit 0 |
| 4 | P1 | U9 Q1 | U11 Q1 |
| 5 | R1 | SW1 bit 1 | SW3 bit 1 |
| 6 | P2 | U9 Q2 | U11 Q2 |
| 7 | R2 | SW1 bit 2 | SW3 bit 2 |
| 8 | P3 | U9 Q3 | U11 Q3 |
| 9 | R3 | SW1 bit 3 | SW3 bit 3 |
| 10 | GND | 0 V | 0 V |
| 11 | P4 | U10 Q0 | U12 Q0 |
| 12 | R4 | SW2 bit 0 | SW4 bit 0 |
| 13 | P5 | U10 Q1 | U12 Q1 |
| 14 | R5 | SW2 bit 1 | SW4 bit 1 |
| 15 | P6 | U10 Q2 | U12 Q2 |
| 16 | R6 | SW2 bit 2 | SW4 bit 2 |
| 17 | P7 | U10 Q3 | U12 Q3 |
| 18 | R7 | SW2 bit 3 | SW4 bit 3 |
| 19 | ~P=Q | ~EQ12 | ~EQ34 |
| 20 | VCC | +5 V | +5 V |

Both outputs are open-collector. R39 and R40 (4.7 kΩ) pull ~EQ12 and ~EQ34 to +5 V; do not rely
on the 74LS00 input current as the pull-up, or the match signal will be slow and noise-prone.

### 2.11 U15 — 74LS00, quad NAND (DIP-14)

| Pin | Name | Connection |
|---|---|---|
| 1 | 1A | ~EQ12 |
| 2 | 1B | ~EQ12 |
| 3 | 1Y | EQ12 (active-high pair 1 equality) |
| 4 | 2A | ~EQ34 |
| 5 | 2B | ~EQ34 |
| 6 | 2Y | EQ34 (active-high pair 2 equality) |
| 7 | GND | 0 V |
| 8 | 3Y | ~MATCH to U16 pin 9 |
| 9 | 3A | EQ12 |
| 10 | 3B | EQ34 |
| 11 | 4Y | MATCH to U16 pin 4 |
| 12 | 4A | ~MATCH |
| 13 | 4B | ~MATCH |
| 14 | VCC | +5 V |

Gates 1 and 2 invert the active-low comparator outputs, gate 3 NANDs the two active-high
equality signals to produce active-low ~MATCH, and gate 4 inverts it to MATCH. Do not NAND
~EQ12 and ~EQ34 directly: that would indicate a match when only one pair agreed.

### 2.12 U16 — 74LS08, quad AND (DIP-14)

| Pin | Name | Connection |
|---|---|---|
| 1 | 1A | ONE_SHOT (U6 pin 3) |
| 2 | 1B | ~DONE (U2 pin 12) |
| 3 | 1Y | CLK_REG |
| 4 | 2A | MATCH (U15 pin 11) |
| 5 | 2B | DONE |
| 6 | 2Y | MATCH_OK |
| 7 | GND | 0 V |
| 8 | 3Y | WRONG |
| 9 | 3A | ~MATCH (U15 pin 8) |
| 10 | 3B | DONE |
| 11–13 | gate 4 | unused: inputs to +5 V, output open |
| 14 | VCC | +5 V |

### 2.13 U17 — ULN2003A, Darlington driver (DIP-16)

| Pin | Name | Connection |
|---|---|---|
| 1 | IN1 | MATCH_OK |
| 2 | IN2 | MATCH_OK |
| 3 | IN3 | WRONG |
| 4 | IN4 | WRONG |
| 5–7 | IN5–IN7 | 0 V (unused) |
| 8 | GND | 0 V |
| 9 | COM | +5 V (coil flyback clamp) |
| 10–12 | OUT7–OUT5 | not connected |
| 13 | OUT4 | red LED cathode |
| 14 | OUT3 | buzzer negative |
| 15 | OUT2 | green LED cathode |
| 16 | OUT1 | relay coil negative |

Each output is an open collector with a built-in freewheeling diode to COM. The relay coil is
connected between +5 V and OUT1; the 1N4007 across the coil is retained as a second layer of
protection and to keep the coil current out of the COM rail.

---

## 3. Keypad wiring

The keypad is nine independent switches, not a matrix. This costs eight extra wires but makes
the logic trivial and avoids ghosting.

| Key | Switch between | Pull-up |
|---|---|---|
| 1 | KEY1 and 0 V | R1 10 kΩ to +5 V |
| 2 | KEY2 and 0 V | R2 10 kΩ to +5 V |
| 3 | KEY3 and 0 V | R3 10 kΩ to +5 V |
| 4 | KEY4 and 0 V | R4 10 kΩ to +5 V |
| 5 | KEY5 and 0 V | R5 10 kΩ to +5 V |
| 6 | KEY6 and 0 V | R6 10 kΩ to +5 V |
| 7 | KEY7 and 0 V | R7 10 kΩ to +5 V |
| 8 | KEY8 and 0 V | R8 10 kΩ to +5 V |
| 9 | KEY9 and 0 V | R9 10 kΩ to +5 V |

Wire the switches so that a shorted or stuck key pulls its encoder input low; the encoder then
reports the highest key pressed, which is the safe failure mode for a keypad.

---

## 4. Display wiring (5161AS, common anode)

| Display pin | Segment | Via | 7447 pin |
|---|---|---|---|
| 1 | e | R17 330 Ω | 9 (~e) |
| 2 | d | R16 330 Ω | 10 (~d) |
| 3 | common anode | +5 V | — |
| 4 | c | R15 330 Ω | 11 (~c) |
| 5 | decimal point | not used | — |
| 6 | b | R14 330 Ω | 12 (~b) |
| 7 | a | R13 330 Ω | 13 (~a) |
| 8 | common anode | +5 V | — |
| 9 | f | R18 330 Ω | 15 (~f) |
| 10 | g | R19 330 Ω | 14 (~g) |

Segment current: `(5.0 − 1.9 − 0.5) / 330 ≈ 8 mA`. The 7447 can sink 24 mA per output, so the
margin is comfortable. Do **not** fit a common-cathode display: the 7447 cannot source
current and the display would stay dark.

---

## 5. Password DIP switches

Each 4-way switch sets one digit; a closed switch is a logic 1. Sixteen 10 kΩ resistors hold
the comparator inputs low when a switch is open.

| Switch | Digit | Bits (MSB → LSB) | Comparator pins |
|---|---|---|---|
| SW1 | 1 | R3 R2 R1 R0 | U13 pins 9, 7, 5, 3 |
| SW2 | 2 | R7 R6 R5 R4 | U13 pins 18, 16, 14, 12 |
| SW3 | 3 | R3 R2 R1 R0 | U14 pins 9, 7, 5, 3 |
| SW4 | 4 | R7 R6 R5 R4 | U14 pins 18, 16, 14, 12 |

A DIP value of 1111 corresponds to decimal 15, which no key can produce; the code space is
therefore limited to digits 1–9 as documented.

---

## 6. Output stage

| Load | Connection |
|---|---|
| Relay coil K1 | +5 V → coil → U17 OUT1 (pin 16) |
| Flyback diode D2 | cathode to +5 V, anode to U17 pin 16 |
| Green LED D3 | +5 V → R20 330 Ω → anode → cathode → U17 OUT2 (pin 15) |
| Buzzer BZ1 | +5 V → positive terminal → negative terminal → U17 OUT3 (pin 14) |
| Red LED D4 | +5 V → R21 330 Ω → anode → cathode → U17 OUT4 (pin 13) |
| Relay contact | COM (pin 11) from +12 V lock supply, NO (pin 14) to strike, NC unused |

With the NO contact, the strike is de-energised when the relay is released, so the door stays
locked on power failure (fail-secure). If the installation requires fail-safe operation,
use the NC contact and move the strike supply accordingly — this is a wiring choice, not a
change to the logic.

---

## 7. Reset

| Node | Connection |
|---|---|
| RESET | S10 to +5 V; R41 10 kΩ to 0 V |
| Loads | U9–U12 pin 15, U7 pin 2 |

RESET is active high. It clears the four registers and the digit counter. The comparators
then compare 0000 0000 0000 0000 with the password, which cannot match because the DIP
password is set to valid digits, so the relay releases immediately.

---

## 8. Net list (principal nets)

| Net | Source pin(s) | Destination pin(s) |
|---|---|---|
| +5V | 7805 OUT | all VCC pins, R1–R9, display pins 3/8, relay coil, LEDs, buzzer |
| GND | 7805 GND | all GND pins, keypad commons, C1–C23, R23–R38, R41 |
| KEY1 | S1 | U1 pin 11 |
| KEY2 | S2 | U1 pin 12 |
| KEY3 | S3 | U1 pin 13 |
| KEY4 | S4 | U1 pin 1 |
| KEY5 | S5 | U1 pin 2 |
| KEY6 | S6 | U1 pin 3 |
| KEY7 | S7 | U1 pin 4 |
| KEY8 | S8 | U1 pin 5 |
| KEY9 | S9 | U1 pin 10 |
| ~S0 | U1 pin 9 | U2 pin 1, U4 pin 1 |
| ~S1 | U1 pin 7 | U2 pin 3, U4 pin 2 |
| ~S2 | U1 pin 6 | U2 pin 5, U4 pin 4 |
| ~S3 | U1 pin 14 | U2 pin 9, U4 pin 5 |
| D0 | U2 pin 2 | U3 pin 7, U9–U12 pin 14 |
| D1 | U2 pin 4 | U3 pin 1, U9–U12 pin 13 |
| D2 | U2 pin 6 | U3 pin 2, U9–U12 pin 12 |
| D3 | U2 pin 8 | U3 pin 6, U9–U12 pin 11 |
| KEY_ACT | U4 pin 6 | R10, U3 pin 4 (~BI) |
| KEY_DB | U5 pin 4 | U2 pin 11 |
| ~KEY_DB | U2 pin 10 | C6 |
| ONE_SHOT | U6 pin 3 | U16 pin 1 |
| CLK_REG | U16 pin 3 | U7 pin 1, U9–U12 pin 7 |
| CNT_Q0 | U7 pin 3 | U8 pin 2 |
| CNT_Q1 | U7 pin 4 | U8 pin 3 |
| DONE | U7 pin 5 | U2 pin 13, U16 pin 5, U16 pin 10 |
| ~DONE | U2 pin 12 | U16 pin 2 |
| ~SEL0–3 | U8 pins 4–7 | U9–U12 pins 9, 10 (each pair) |
| ~EQ12 | U13 pin 19 | U15 pins 1, 2 |
| ~EQ34 | U14 pin 19 | U15 pins 4, 5 |
| EQ12 | U15 pin 3 | U15 pin 9 |
| EQ34 | U15 pin 6 | U15 pin 10 |
| ~MATCH | U15 pin 8 | U15 pins 12, 13; U16 pin 9 |
| MATCH | U15 pin 11 | U16 pin 4 |
| MATCH_OK | U16 pin 6 | U17 pins 1, 2 |
| WRONG | U16 pin 8 | U17 pins 3, 4 |
| RESET | S10, R41 | U7 pin 2, U9–U12 pin 15 |

---

## 9. Unused inputs and outputs

Floating TTL inputs are not acceptable: they pick up noise and increase supply current.
The design ties every unused input to a defined level.

| Device | Unused element | Treatment |
|---|---|---|
| U4 74LS20 | gate 2 | inputs to +5 V, output open |
| U5 74LS14 | gates 3–6 | inputs to 0 V, outputs open |
| U8 74LS139 | decoder 2 | ~E high; inputs low; outputs open |
| U16 74LS08 | gate 4 | inputs to +5 V, output open |
| U7 74LS393 | counter 2 | MR and CP low; outputs open |
| U17 ULN2003A | channels 5–7 | inputs low; outputs open |

---

## 10. Decoupling and layout rules

1. Place a 100 nF capacitor between VCC and GND at every IC, within 10 mm of the pins.
2. Keep the 555 timing components (R11, C5) away from the relay and the regulator; use a
   film capacitor for C5 if the pulse width must be repeatable.
3. Run the relay, buzzer and LED return currents on separate wires to the regulator ground
   (star ground at C1/C3).
4. Keep the keypad lines short or twisted with a ground return; the 10 kΩ pull-ups are
   relatively high impedance.
5. Use sockets for all 17 ICs.
6. Fit the 4.7 kΩ pull-ups R39/R40 on the 74LS688 outputs; the comparators are open-collector.
7. Fuse the 9 V input at 0.5 A and fit the reverse-polarity diode before the switch.

---

## 11. Design limits

| Parameter | Limit | Consequence |
|---|---|---|
| 74LS output sink | 8 mA | Never drive a relay or LED directly from a gate |
| 74LS output source | 0.4 mA | TTL outputs are not meant to source current |
| 7447 output sink | 24 mA | 8 mA per segment is safe |
| ULN2003A per channel | 500 mA | Relay (40 mA) and buzzer (30 mA) are well inside |
| 7805 junction | 125 °C | 1 W requires a heatsink |
| 74LS input HIGH | 2.0 V min | 10 kΩ pull-ups give ≈4.3 V |
| 555 trigger | < 1/3 VCC | Differentiated edge is clamped by the internal diode |

---

## 12. Datasheets

1. Texas Instruments, *SN74147 / SN74LS147 10-Line to 4-Line Priority Encoders*.
2. Texas Instruments, *SN7447A BCD-to-Seven-Segment Decoders/Drivers*.
3. Texas Instruments, *SN74LS04 Hex Inverters*.
4. Texas Instruments, *SN74LS20 Dual 4-Input Positive-NAND Gates*.
5. Texas Instruments, *SN74LS14 Hex Schmitt-Trigger Inverters*.
6. Texas Instruments, *NE555 Precision Timers*.
7. Texas Instruments, *SN74LS393 Dual 4-Bit Binary Counters*.
8. Texas Instruments, *SN74LS139 Dual 2-Line to 4-Line Decoders/Demultiplexers*.
9. Texas Instruments, *SN74LS173 4-Bit D-Type Registers with 3-State Outputs*.
10. Texas Instruments, *SN74LS688 8-Bit Magnitude/Identity Comparators*.
11. Texas Instruments, *SN74LS00 Quad 2-Input Positive-NAND Gates*.
12. Texas Instruments, *SN74LS08 Quad 2-Input Positive-AND Gates*.
13. Texas Instruments, *ULN2003A Darlington Transistor Arrays*.
14. Texas Instruments, *LM7805 3-Terminal Positive Voltage Regulators*.
15. Vishay / Everlight, *5161AS 0.56-inch Seven-Segment Display*.

Datasheet links are listed in Section 16 of the project report.
