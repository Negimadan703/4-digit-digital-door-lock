# 4-Digit Digital Door Lock

**Design and Implementation with 74LS TTL Logic**

Project Report submitted for the Project-Based Learning (PBL) component of
**TEC-302: Digital Electronics**, Third Semester, B.Tech Electronics and Communication Engineering,
Graphic Era Deemed to be University, Dehradun.

**Submitted by:** Madan Singh (University Roll No. 2026946)
**Supervisor:** Prof. (Dr.) Vikas Rathi
**Session:** 2025–26

> This Markdown file is the source text of `PROJECT_REPORT.pdf`. Figure previews are in
> `images/`; the editable SVG sources are in `docs/diagrams/`.

---

# Certificate

This is to certify that the project report entitled **“4-Digit Digital Door Lock”**, submitted by **Mr. Madan Singh (University Roll No. 2026946)** of the Department of Electronics and Communication Engineering, Graphic Era Deemed to be University, Dehradun, in partial fulfilment of the requirements of the Project-Based Learning component of **TEC-302: Digital Electronics** for the Third Semester, has been carried out under my supervision and guidance.

The work presented in this report is original and has been completed satisfactorily. It has not been submitted elsewhere for the award of any other degree or diploma.

<br/>

**Prof. (Dr.) Vikas Rathi**
Project Supervisor
Department of Electronics and Communication Engineering
Graphic Era Deemed to be University, Dehradun

<br/>

**Head of Department**
Department of Electronics and Communication Engineering
Graphic Era Deemed to be University, Dehradun

Date: ____________________
Place: Dehradun

# Declaration

I, **Madan Singh**, hereby declare that the project report entitled **“4-Digit Digital Door Lock”**, submitted for the Project-Based Learning component of TEC-302: Digital Electronics, is a record of the design work carried out by me under the supervision of **Prof. (Dr.) Vikas Rathi**.

I further declare that:

- the circuit architecture, component selection, and documentation presented in this report are my own work;
- all datasheets, textbooks, and web resources consulted have been acknowledged in the References section;
- the report does not contain any material that has been copied from any source without proper attribution;
- the report has not been submitted, in whole or in part, for any other academic award.

Where the status of the hardware is described as pending, the report states this explicitly; no measurement or test result has been reported that has not actually been obtained.

<br/>

**Madan Singh**
University Roll No. 2026946
Department of Electronics and Communication Engineering
Graphic Era Deemed to be University, Dehradun

Date: ____________________

# Acknowledgement

I would like to express my sincere gratitude to **Prof. (Dr.) Vikas Rathi**, my project supervisor, for his guidance throughout the design of this project. His suggestions on combinational and sequential logic design, and on the importance of verifying a circuit before presenting it, shaped both the architecture and the documentation presented here.

I am thankful to the **Department of Electronics and Communication Engineering**, Graphic Era Deemed to be University, Dehradun, for access to the laboratory facilities and component library used in developing this design, and to the faculty of **TEC-302: Digital Electronics** for the coursework on Boolean minimisation, encoders and decoders, comparators, flip-flops, registers, counters, and logic families that this project applies.

I also thank my classmates and laboratory partners for many useful discussions on TTL interfacing and power-supply design.

Finally, I thank my family for their constant support and encouragement.

**Madan Singh**

# Abstract

This report documents the design of a four-digit electronic door lock implemented entirely with small-scale and medium-scale integrated circuits from the 74LS TTL family. The system accepts a four-digit code from a nine-key keypad, shows each digit as it is entered on a seven-segment display, stores the four digits in a register file, compares the stored code with a hard-wired password, and releases a fail-secure relay only when the complete code matches.

The design is organised as five subsystems: input encoding, digit display, timing and control, code storage and comparison, and the output driver. A 74147 priority encoder converts the decimal key press into active-low BCD, which is corrected by a 74LS04 inverter array and used both to drive a 7447 seven-segment decoder and to feed the register file. Four 74LS173 four-bit registers, addressed in sequence by a 74LS393 counter and a 74LS139 decoder, hold one digit each. Two 74LS688 eight-bit identity comparators compare the 16-bit entered code with a 16-bit password set on DIP switches. A 74LS00/74LS08 logic block combines the two equality outputs with a “code complete” flag and drives a ULN2003A Darlington array, which operates the relay, a buzzer, and the status LEDs.

A key-press detector (74LS20) feeding an RC network, a 74LS14 Schmitt trigger and a 555 monostable generates exactly one clean load pulse per key press of approximately 110 ms, eliminating contact bounce and preventing multiple registrations of the same digit.

The report presents the problem statement, objectives, literature review, system architecture, complete pin-level circuit description, power budget, bill of materials, test plan, limitations, and future scope. The design in this report is **design-verified on paper**; physical assembly and measurement are recorded as *To Be Provided* at the time of submission.

**Keywords:** digital lock, 74147 priority encoder, 7447 seven-segment decoder, 74LS173 register, 74LS688 comparator, 555 timer, TTL, access control.

## Contents

- 1. Introduction
  - 1.1 Scope of this report
  - 1.2 Design at a glance
- 2. Problem Statement
- 3. Objectives
- 4. Literature Review
  - 4.1 Digital code locks with SSI/MSI logic
  - 4.2 Encoders and decoders
  - 4.3 Registers, counters and comparators
  - 4.4 Timing and debounce
  - 4.5 Logic family and interfacing
  - 4.6 Gap addressed by this project
- 5. Proposed Methodology
  - 5.1 Design rules adopted
  - 5.2 Verification strategy
- 6. System Architecture
  - 6.1 Subsystem responsibilities
  - 6.2 Signal interface
  - 6.3 Operating sequence
- 7. Hardware and Software Requirements
  - 7.1 Hardware requirements
  - 7.2 Software requirements
  - 7.3 Electrical requirements and limits
- 8. Circuit Design
  - 8.1 Power supply
  - 8.2 Keypad and encoder
  - 8.3 Encoding and display chain
  - 8.4 Display wiring
  - 8.5 Key detection, debounce and load pulse
  - 8.6 Digit counter and register select
  - 8.7 Register file
  - 8.8 Password and comparison
  - 8.9 Match logic and output driver
  - 8.10 Reset
  - 8.11 Pin configuration summary
- 9. Implementation
  - 9.1 Design status
  - 9.2 Recommended assembly order
  - 9.3 Power budget
  - 9.4 Wiring practice
- 10. Working Principle
  - 10.1 Entering a digit
  - 10.2 Generating one clock per press
  - 10.3 Storing the digits
  - 10.4 Comparing and acting
  - 10.5 Timing summary
- 11. Results and Testing
  - 11.1 Design verification (paper)
  - 11.2 Test plan
  - 11.3 Results
- 12. Applications
- 13. Limitations
- 14. Future Scope
- 15. Conclusion
- 16. References
- Appendix A — Net and Connector Reference

---

# 1. Introduction

Access control is one of the first problems that a digital electronics student can solve end to end: it needs an input device, an encoding stage, a memory element, a decision element, and an actuator. A door lock therefore exercises almost the whole undergraduate digital design syllabus — combinational minimisation, encoders and decoders, comparators, registers, counters, and the electrical limits of a logic family.

Mechanical locks are cheap but inflexible: changing the key means changing the hardware, and every authorised user needs a copy. Electronic locks replace the mechanical key with a code, which can be changed without touching the lock mechanism, can be revoked, and can be combined with alarms and audit functions.

This project implements a four-digit electronic door lock using 74LS-series TTL integrated circuits only. No microcontroller and no firmware are used: every function, from key encoding to code comparison, is realised with combinational and sequential logic. The design is deliberately kept within the component set available in a college laboratory, and every section of the report explains *why* a particular device was chosen and what its electrical limits are.

The project is submitted as the Project-Based Learning (PBL) component of **TEC-302: Digital Electronics**, Third Semester, Department of Electronics and Communication Engineering, Graphic Era Deemed to be University, Dehradun.

## 1.1 Scope of this report

The report covers the complete design of the lock: requirements, architecture, pin-level circuit description, power budget, bill of materials, test plan, and limitations. The circuit has been designed and reviewed schematic-by-schematic; physical assembly and measurement are marked **To Be Provided** wherever a measured value would otherwise be quoted.

## 1.2 Design at a glance

| Item | Specification |
|---|---|
| Code length | 4 digits |
| Digit set | 1–9 (the 74147 encoder has no zero input; see Section 13) |
| Number of codes | 9^4 = 6561 |
| Logic family | 74LS TTL, 5 V |
| Display | Single common-anode seven-segment display, digit being entered |
| Storage | 4 × 74LS173 4-bit registers (16 bits) |
| Comparison | 2 × 74LS688 8-bit identity comparators |
| Timing | 555 monostable, ≈110 ms per key press |
| Output | 5 V SPDT relay (fail-secure), buzzer, green/red status LEDs |
| Supply | 9 V DC input, 7805 regulated 5 V |
| Estimated current | ≈0.30 A at 5 V (calculated; measurement *To Be Provided*) |

# 2. Problem Statement

A conventional mechanical lock has three practical weaknesses in an institutional setting:

1. **Key management.** Every copy of the key is a permanent credential. Lost keys cannot be revoked without replacing the lock, and duplicated keys are difficult to detect.
2. **No record and no alarm.** A mechanical lock cannot report that it was tampered with, and it cannot lock out a person who is trying many keys.
3. **Poor fit for shared doors.** Laboratories, staff rooms and hostels need a credential that can be changed when a student graduates or a staff member leaves.

An electronic lock solves the first problem by making the credential a code rather than a piece of metal. The code is entered on a keypad, checked by logic, and the lock is released electrically only if the whole code matches.

The engineering problem is therefore:

> Design a four-digit code lock that (a) accepts digits from a keypad, (b) displays each digit as it is entered so the user gets feedback, (c) stores the four digits, (d) compares them with a changeable password, (e) energises a relay only on a complete match, and (f) does none of this reliably unless key bounce and unauthorised partial entries are handled correctly.

The constraint is that the design must use discrete 74LS logic rather than a microcontroller, so that it demonstrates the course content rather than hiding it inside software.

# 3. Objectives

The objectives of the project are:

1. To design a four-digit code lock using 74LS-series combinational and sequential logic.
2. To convert a decimal key press into BCD using a 74147 priority encoder and to correct its active-low output using a 74LS04 inverter array.
3. To display the digit being entered on a seven-segment display driven by a 7447 decoder.
4. To store each of the four digits in a separate 4-bit register, selected in sequence by a counter and a decoder.
5. To compare the stored 16-bit code with a hard-wired 16-bit password using 74LS688 identity comparators.
6. To generate exactly one load pulse per key press using an RC network, a Schmitt trigger and a 555 monostable, so that contact bounce cannot duplicate a digit.
7. To drive a fail-secure relay, a buzzer and status LEDs from the comparison result using a ULN2003A driver array.
8. To document the design at pin level, with a bill of materials, power budget, test plan and safety precautions, so that the circuit can be assembled and verified by another student.

# 4. Literature Review

## 4.1 Digital code locks with SSI/MSI logic

The classical implementation of a digital combination lock uses a priority encoder to turn a key press into binary, a comparator to test the entered value against a stored value, and a latch to hold the “unlocked” state. The All About Circuits *Digital Integrated Circuits* experiment on combination locks describes exactly this structure and is the closest published reference for the present design. It demonstrates the encoder–comparator–latch chain but, like most textbook examples, stops at a single digit.

Extending the idea to four digits requires a memory element per digit and a way to address those elements in sequence. That is the point where registers, counters and decoders enter the design, and it is the part that distinguishes this project from the single-digit exercise.

## 4.2 Encoders and decoders

The 74147 is a 10-line-to-4-line priority encoder. It accepts nine active-low inputs (1–9) and produces the 9’s complement of the highest-priority input in BCD, also active-low. Because the outputs are active-low, an active-high decoder such as the 7447 cannot be connected directly; a 74LS04 inverter array is required. This polarity detail is the most common wiring error in student implementations of the 74147–7447 pair and is treated explicitly in Section 8.4.

The 7447 is a BCD-to-seven-segment decoder/driver with active-low, open-collector outputs, intended for common-anode displays. Its lamp-test (~LT) and ripple-blanking (~RBI) inputs must be tied high for normal display, and its blanking input (~BI) must be high to enable the display; in this design ~BI is driven by KEY_ACT so that the panel is blank at idle. The 7448 is the common-cathode counterpart; the two devices are not interchangeable.

## 4.3 Registers, counters and comparators

The 74LS173 is a 4-bit D-type register with three-state outputs, a common clock, two active-low load-enable inputs, and an asynchronous master reset. It is well suited to a register file because a single decoded load line can select which register in the file captures the bus.

The 74LS393 contains two independent 4-bit ripple counters with asynchronous master reset. One half is used here to count key presses and to flag the fourth digit; the other half is left unused.

The 74LS688 is an 8-bit identity comparator with active-low “P = R” output and an active-low output enable. Two devices compare the 16-bit entered code with the 16-bit password, which is more economical than four 4-bit magnitude comparators.

## 4.4 Timing and debounce

Mechanical switches bounce for 1–10 ms. A counter or register clocked directly from a key will register several transitions per press. The standard remedies are an RC low-pass filter followed by a Schmitt trigger, or a monostable that produces one fixed-width pulse per press. This design uses both: a pair of 74LS14 Schmitt inverters cleans the edge, and a 555 monostable produces a single 110 ms pulse. The rising edge of that pulse loads the selected register; its falling edge advances the digit counter. Using opposite edges of one gated clock guarantees that the load happens before the counter moves to the next register.

## 4.5 Logic family and interfacing

The 74LS family was chosen because it is available in the laboratory, is TTL-compatible at 5 V, and has well-documented drive limits: 8 mA sink, 0.4 mA source per output. Those limits are the reason the relay, buzzer and LEDs are driven through a ULN2003A rather than directly from a gate. The design also respects the rule that unused TTL inputs must not be left floating, although for robust behaviour all encoder inputs are pulled up with 10 kΩ resistors.

## 4.6 Gap addressed by this project

Published student projects in this area are usually either single-digit locks built from an encoder and a comparator, or microcontroller locks in which the logic is hidden in firmware. This project fills the gap by implementing a genuine four-digit lock entirely in MSI logic, with explicit sequencing, storage, comparison and debounce, and by documenting the electrical design rather than only the block diagram.

# 5. Proposed Methodology

The design followed a six-stage flow.

1. **Requirement analysis.** Fix the code length, digit set, supply, output device and user feedback.
2. **Architecture partitioning.** Split the system into input encoding, display, timing and control, storage and comparison, and output driving, with a defined signal interface between each pair of blocks.
3. **Device selection.** Choose one device per function, checking availability, logic polarity and fan-out.
4. **Pin-level design.** Assign every pin, write the connection tables, and verify signal polarity at each interface.
5. **Timing design.** Size the debounce and monostable components, and define the exact edge on which the registers are clocked.
6. **Verification planning.** Write the test cases before assembly, so that the circuit can be checked block by block and then as a whole.

## 5.1 Design rules adopted

| Rule | Reason |
|---|---|
| 5 V regulated supply, 100 nF decoupling at every IC | TTL switching current spikes; the 7805 needs a stable load |
| 10 kΩ pull-ups on all encoder inputs | Defines the idle level; TTL floating inputs are not a design method |
| Active-low signals named with a leading tilde (~S0) | Prevents polarity mistakes at interfaces |
| Unused inputs tied to a defined level | Floating TTL inputs pick up noise and increase supply current |
| Outputs never loaded beyond datasheet limits | 74LS sources only 0.4 mA; loads go through a driver |
| One clock edge per key press | Bounce must not reach the counter or the registers |

## 5.2 Verification strategy

Because the circuit is built from independent MSI blocks, it is verified block by block before the complete system is tested:

1. Power supply: 5.00 V ± 0.25 V at no load and at full load.
2. Encoder: each key produces the expected active-low code and the inverter produces the expected BCD.
3. Display: each digit 1–9 is displayed correctly.
4. Timing: one pulse per press, width ≈110 ms, no retrigger while the key is held.
5. Storage: digit *n* lands in register *n* only.
6. Comparison: equality output for the correct code, inequality for every single-digit error.
7. Output: relay operates only on a complete match; buzzer only on a wrong complete code.

The detailed test cases are listed in Section 11 and repeated in `testing/TEST_PLAN.md`.

# 6. System Architecture

The lock is organised into five subsystems with a single shared 4-bit BCD bus and a single shared clock. Figure 6.1 shows the data path (vertical, centre column) and the control path (left column).

![Figure 6.1 — v2 system architecture. The data path runs from the keypad to the relay; the control path generates the load pulse and the register-select signals.](images/fig_architecture.png)

## 6.1 Subsystem responsibilities

| Subsystem | Devices | Responsibility |
|---|---|---|
| Input encoding | 74147, 74LS04 | Convert a key press to a 4-bit BCD value |
| Display | 7447, seven-segment display | Show the digit being entered |
| Timing and control | 74LS20, 74LS14, 555, 74LS393, 74LS139 | Detect a press, debounce it, produce one pulse, count digits, select a register |
| Storage and comparison | 4 × 74LS173, 2 × 74LS688, DIP switches | Hold the four entered digits and compare them with the password |
| Output driving | 74LS00, 74LS08, ULN2003A, relay, buzzer, LEDs | Decide match/wrong and operate the loads |

## 6.2 Signal interface

| Signal | Width | Source | Destination | Meaning |
|---|---|---|---|---|
| KEY1–KEY9 | 9 | Keypad | 74147 E1–E9 | Active-low key lines |
| ~S0–~S3 | 4 | 74147 | 74LS04, 74LS20 | Active-low encoded digit |
| D0–D3 | 4 | 74LS04 | 7447, 74LS173 | Active-high BCD bus |
| KEY_ACT | 1 | 74LS20 | 74LS14, 7447 ~BI | High while any key is pressed; enables the display |
| KEY_DB | 1 | 74LS14 | 74LS04 (inverter) | Debounced key-active |
| ONE_SHOT | 1 | 555 | 74LS08 | 110 ms high pulse per press |
| CLK_REG | 1 | 74LS08 | 74LS393 CP, 74LS173 CP | Rising edge loads, falling edge counts |
| CNT_Q0, CNT_Q1 | 2 | 74LS393 | 74LS139 | Digit position 0–3 |
| DONE | 1 | 74LS393 Q2 | 74LS08, 74LS04 | High after the fourth digit |
| ~SEL0–~SEL3 | 4 | 74LS139 | 74LS173 E1/E2 | Select the register to load |
| ~EQ12, ~EQ34 | 2 | 74LS688 | 74LS00 | Active-low equality of digit pairs |
| EQ12, EQ34 | 2 | 74LS00 | 74LS00 | Active-high equality of digit pairs |
| ~MATCH | 1 | 74LS00 | 74LS08 | Active-low match |
| MATCH | 1 | 74LS00 | 74LS08 | High when all 16 bits match |
| MATCH_OK | 1 | 74LS08 | ULN2003A IN1, IN2 | Unlock command |
| WRONG | 1 | 74LS08 | ULN2003A IN3, IN4 | Wrong-code alarm |

## 6.3 Operating sequence

Figure 6.2 summarises the operation. After reset, the counter is at zero and register 1 is selected. Each key press is encoded and displayed; the rising edge of the 110 ms pulse then loads the selected register, and the falling edge advances the counter. When the fourth digit has been loaded, the counter’s Q2 output goes high, the gated clock is held low so that further presses cannot overwrite the code, and the comparators are enabled. The relay is energised only if all 16 bits match; otherwise the buzzer and red LED are activated until reset.

![Figure 6.2 — Operation flowchart. A wrong code produces the alarm state until the reset button is pressed.](images/fig_flowchart.png)


# 7. Hardware and Software Requirements

## 7.1 Hardware requirements

| Category | Requirement |
|---|---|
| Regulated supply | 5 V DC, ≥ 500 mA (7805 from a 9 V, 1 A adapter) |
| Input supply | 9 V DC, centre-positive, 1 A |
| Logic family | 74LS TTL, DIP packages |
| Keypad | 9 momentary push buttons (1–9), 10 kΩ pull-ups |
| Display | Common-anode seven-segment display, 0.56 in (e.g. 5161AS) |
| Relay | 5 V SPDT, coil ≈ 125 Ω (e.g. FTR-LYCA005 or SRD-05VDC-SL-C) |
| Buzzer | 5 V active buzzer, ≤ 30 mA |
| Password setting | 4 × 4-way DIP switches |
| Prototyping | Breadboard or soldered perfboard, 22 AWG hook-up wire |
| Instruments | Digital multimeter, regulated bench supply, oscilloscope (for timing) |

A complete component list with reference designators, quantities and remarks is provided in `hardware/bom/BILL_OF_MATERIALS.xlsx`. Unit prices are left as **To Be Provided** because no purchase invoices were available at the time of writing.

## 7.2 Software requirements

The project contains **no firmware and no application software**. All functionality is implemented in hardware. The following tools are used only for design and documentation:

| Tool | Version | Purpose |
|---|---|---|
| KiCad | 9.x | Schematic capture (project file: To Be Provided) |
| Python | 3.12 | Figure generation and report build scripts |
| Tesseract OCR | 5.x | Reading scanned component markings (optional) |
| Git | 2.47+ | Version control |

## 7.3 Electrical requirements and limits

| Parameter | Value | Source |
|---|---|---|
| Logic supply | 4.75–5.25 V | 74LS datasheet |
| Output sink current | 8 mA per gate output | 74LS datasheet |
| Output source current | 0.4 mA per gate output | 74LS datasheet |
| Input HIGH current | 20 µA typical | 74LS datasheet |
| Relay coil current | ≈40 mA at 5 V | relay datasheet |
| ULN2003A sink current | 500 mA per channel | ULN2003A datasheet |
| 555 monostable period | 110 ms | 1.1 × 100 kΩ × 1 µF |

# 8. Circuit Design

This section describes each block at pin level. Net names follow the convention that an active-low signal carries a leading tilde, for example ~S0.

## 8.1 Power supply

The 9 V input passes through a reverse-polarity diode (1N4007) and the power switch to the 7805 regulator. C1 (100 µF) is the input bulk capacitor, C3 (10 µF) and C2 (100 nF) are the output bulk and high-frequency capacitors, and a 100 nF capacitor is placed at every IC supply pin.

![Figure 8.1 — Power supply. 9 V is regulated to 5 V; the 7805 requires a heatsink at the estimated load.](images/fig_power.png)

**Calculated dissipation.** At an estimated load of 0.31 A, the regulator drops approximately 8.3 V − 5.0 V = 3.3 V and dissipates 3.3 × 0.31 ≈ 1.0 W. A small clip-on heatsink is therefore required; this is a calculation, not a measurement.

## 8.2 Keypad and encoder

Each key connects its encoder input E*n* to ground when pressed. A 10 kΩ resistor from E*n* to +5 V defines the idle level. The 74147 encodes the highest-numbered pressed key:

| Key | E input (pin) | ~S3 ~S2 ~S1 ~S0 | D3 D2 D1 D0 after inversion |
|---|---|---|---|
| none | — | 1 1 1 1 | 0 0 0 0 |
| 1 | E1 (11) | 1 1 1 0 | 0 0 0 1 |
| 2 | E2 (12) | 1 1 0 1 | 0 0 1 0 |
| 3 | E3 (13) | 1 1 0 0 | 0 0 1 1 |
| 4 | E4 (1) | 1 0 1 1 | 0 1 0 0 |
| 5 | E5 (2) | 1 0 1 0 | 0 1 0 1 |
| 6 | E6 (3) | 1 0 0 1 | 0 1 1 0 |
| 7 | E7 (4) | 1 0 0 0 | 0 1 1 1 |
| 8 | E8 (5) | 0 1 1 1 | 1 0 0 0 |
| 9 | E9 (10) | 0 1 1 0 | 1 0 0 1 |

The table makes the polarity problem explicit: the encoder emits the *complement* of the digit, so the 74LS04 is not optional. Without it, the display sees codes 10–15 for keys 1–5, which the 7447 treats as invalid and blanks.

## 8.3 Encoding and display chain

![Figure 8.2 - Input, encoding and display chain with pin-level signal names. KEY_ACT drives the 7447 ~BI input so the display is blank at idle.](images/fig_input_chain.png)

Connections:

| From | Pin | To | Pin | Net |
|---|---|---|---|---|
| 74147 ~S0 | 9 | 74LS04 1A | 1 | ~S0 |
| 74147 ~S1 | 7 | 74LS04 2A | 3 | ~S1 |
| 74147 ~S2 | 6 | 74LS04 3A | 5 | ~S2 |
| 74147 ~S3 | 14 | 74LS04 4A | 9 | ~S3 |
| 74LS04 1Y | 2 | 7447 A | 7 | D0 |
| 74LS04 2Y | 4 | 7447 B | 1 | D1 |
| 74LS04 3Y | 6 | 7447 C | 2 | D2 |
| 74LS04 4Y | 8 | 7447 D | 6 | D3 |
| 74LS04 1Y–4Y | 2,4,6,8 | 74LS173 D0–D3 | 14,13,12,11 | D0–D3 bus |

## 8.4 Display wiring

The 7447 outputs are open-collector and active-low. Each segment output drives the corresponding display cathode through a 330 Ω resistor; the display common anode goes to +5 V. With a 5 V supply and a 330 Ω resistor, the segment current is approximately (5 − 1.9 − 0.5) / 330 ≈ 8 mA, which is within the 7447 sink rating of 24 mA per output.

| 7447 output | Pin | Resistor | Display pin (5161AS) |
|---|---|---|---|
| ~a | 13 | R13 330 Ω | 7 (a) |
| ~b | 12 | R14 330 Ω | 6 (b) |
| ~c | 11 | R15 330 Ω | 4 (c) |
| ~d | 10 | R16 330 Ω | 2 (d) |
| ~e | 9 | R17 330 Ω | 1 (e) |
| ~f | 15 | R18 330 Ω | 9 (f) |
| ~g | 14 | R19 330 Ω | 10 (g) |
| — | — | — | 3, 8 (common anode) to +5 V |

~LT (pin 3) and ~RBI (pin 5) are tied to +5 V. ~BI (pin 4) is driven by KEY_ACT, so the display is blank while no key is pressed and enabled while a digit is being entered. Without this connection the display would show “0” at idle, because the encoder outputs 1111 and the inverter therefore presents 0000 to the decoder.

## 8.5 Key detection, debounce and load pulse

![Figure 8.3 — Timing and control chain. One clean pulse is produced per key press; the register loads on its rising edge and the counter advances on its falling edge.](images/fig_control_chain.png)

1. **Detection.** A 74LS20 four-input NAND gate monitors ~S0–~S3. When no key is pressed all four are high and the output is low; when any key is pressed at least one input is low and the output goes high. The output is KEY_ACT.
2. **Debounce.** R10 (10 kΩ) and C4 (100 nF) form a low-pass filter with a time constant of 1 ms, and two cascaded 74LS14 Schmitt inverters convert the filtered signal into a clean, non-inverting KEY_DB.
3. **Edge trigger.** KEY_DB is inverted by a 74LS04 gate (pins 11→10) to ~KEY_DB, which is differentiated by C6 (10 nF) and R12 (100 kΩ) into the 555 trigger input. Only the falling edge at the start of a press can pull TRIG below VCC/3.
4. **One-shot.** The 555 is wired as a monostable with R11 = 100 kΩ and C5 = 1 µF, giving T = 1.1 RC ≈ 110 ms. Its output is HIGH for the duration of the pulse.
5. **Clock.** The 555 output is gated with ~DONE in a 74LS08 gate to produce CLK_REG = ONE_SHOT · ~DONE. The **rising** edge at the start of the pulse loads the selected 74LS173; the **falling** edge at the end of the pulse advances the 74LS393. Because both actions are driven by opposite edges of the same signal, the register is always loaded before the counter moves on, and the encoder output has settled for roughly 0.4 ms (the debounce delay) before the load edge arrives.

After the fourth digit, DONE is high, ~DONE is low, CLK_REG is held low, and further key presses can neither load a register nor advance the counter.

## 8.6 Digit counter and register select

The 74LS393 first counter is clocked by the falling edge of CLK_REG and cleared by the reset line. Its outputs Q0 and Q1 drive the 74LS139 decoder inputs A0 and A1; Q2 is the DONE flag.

| Count | Q1 Q0 | ~SEL0 (pin 4) | ~SEL1 (pin 5) | ~SEL2 (pin 6) | ~SEL3 (pin 7) | Register loaded |
|---|---|---|---|---|---|---|
| 0 | 0 0 | 0 | 1 | 1 | 1 | REG1 (digit 1) |
| 1 | 0 1 | 1 | 0 | 1 | 1 | REG2 (digit 2) |
| 2 | 1 0 | 1 | 1 | 0 | 1 | REG3 (digit 3) |
| 3 | 1 1 | 1 | 1 | 1 | 0 | REG4 (digit 4) |
| 4 | 0 0 | — | — | — | — | clock inhibited, DONE = 1 |

The second half of the 74LS139 is disabled by tying its enable input (pin 15) to +5 V and its address inputs to ground. Its outputs are left unconnected.

## 8.7 Register file

Each 74LS173 stores one digit:

| Signal | Pin | Connection |
|---|---|---|
| D0–D3 | 14, 13, 12, 11 | BCD bus D0–D3 |
| CP | 7 | CLK_REG (rising edge; common to all four registers) |
| E1, E2 | 9, 10 | ~SEL*n* from the decoder (tied together) |
| OE1, OE2 | 1, 2 | Ground (outputs permanently enabled) |
| MR | 15 | RESET (active high) |
| Q0–Q3 | 3, 4, 5, 6 | Comparator P inputs |

Because only one ~SEL line is low at a time, the rising edge of CLK_REG loads exactly one register even though all four see the same clock and the same data bus.

## 8.8 Password and comparison

The password is set on four 4-way DIP switches. Each switch connects its bit to +5 V when closed; a 10 kΩ resistor network holds the bit low when open.

| Comparator | P inputs | R inputs | Output |
|---|---|---|---|
| IC13 (digits 1–2) | REG1 Q0–Q3, REG2 Q0–Q3 | Password digit 1, digit 2 | ~EQ12 (pin 19) |
| IC14 (digits 3–4) | REG3 Q0–Q3, REG4 Q0–Q3 | Password digit 3, digit 4 | ~EQ34 (pin 19) |

Both comparators have ~G (pin 1) tied to ground. The outputs are open-collector and active-low: a low level means the two 8-bit words are equal. R39 and R40 (4.7 kΩ) pull ~EQ12 and ~EQ34 to +5 V, so the 74LS00 sees a defined high level instead of relying on its own input current as the pull-up.

## 8.9 Match logic and output driver

| Gate | Inputs | Output | Function |
|---|---|---|---|
| 74LS00 gate 1 | ~EQ12, ~EQ12 | EQ12 | Pair 1 equal (active high) |
| 74LS00 gate 2 | ~EQ34, ~EQ34 | EQ34 | Pair 2 equal (active high) |
| 74LS00 gate 3 | EQ12, EQ34 | ~MATCH | Low only when both pairs are equal |
| 74LS00 gate 4 | ~MATCH, ~MATCH | MATCH | Inverted match |
| 74LS08 gate 1 | ONE_SHOT, ~DONE | CLK_REG | Load/count clock; held low after four digits |
| 74LS08 gate 2 | MATCH, DONE | MATCH_OK | Unlock command |
| 74LS08 gate 3 | ~MATCH, DONE | WRONG | Alarm command |

The two active-low equality signals cannot be NANDed directly: NAND(~EQ12, ~EQ34) is high when only one pair agrees, which would unlock the door on a partly correct code. Gates 1 and 2 therefore invert each comparator output to active-high EQ12 and EQ34, gate 3 NANDs them to produce active-low ~MATCH, and gate 4 restores the active-high MATCH used by the 74LS08.

The ULN2003A converts these logic levels into load currents:

| Channel | Input | Load | Behaviour |
|---|---|---|---|
| 1 | MATCH_OK | Relay coil K1 | Energised only on a complete match |
| 2 | MATCH_OK | Green LED D3 via R20 | Lit while unlocked |
| 3 | WRONG | Buzzer BZ1 | Sounds on a wrong complete code |
| 4 | WRONG | Red LED D4 via R21 | Lit while the alarm is active |

![Figure 8.4 — Output stage. The ULN2003A sinks the relay, buzzer and LED currents; the 1N4007 protects it from the coil’s back-EMF.](images/fig_output_stage.png)

The relay contact is wired in series with the supply of an electric strike. With the NO contact (pin 14) used, the strike is unpowered when the relay is released, so the door remains locked if power fails.

## 8.10 Reset

A momentary push button connects the RESET line to +5 V; R41 (10 kΩ) holds it low when released. RESET drives the master-reset inputs of the four 74LS173 registers (pin 15) and the 74LS393 counter (pin 2), clearing the stored code and returning the register-select logic to REG1.

## 8.11 Pin configuration summary

| Device | Supply pins | Inputs used | Outputs used |
|---|---|---|---|
| 74147 | 16 VCC, 8 GND | E1–E9: 11,12,13,1,2,3,4,5,10 | ~S0–~S3: 9,7,6,14 |
| 74LS04 | 14 VCC, 7 GND | 1,3,5,9,11,13 | 2,4,6,8,10,12 |
| 7447 | 16 VCC, 8 GND | A,B,C,D: 7,1,2,6; ~BI: 4 | ~a–~g: 13,12,11,10,9,15,14 |
| 74LS20 | 14 VCC, 7 GND | 1,2,4,5 | 6 |
| 74LS14 | 14 VCC, 7 GND | 1,3 | 2,4 |
| NE555 | 8 VCC, 1 GND | 2,4,5,6,7 | 3 |
| 74LS393 | 14 VCC, 7 GND | 1,2 | 3,4,5 |
| 74LS139 | 16 VCC, 8 GND | 1,2,3 | 4,5,6,7 |
| 74LS173 | 16 VCC, 8 GND | 9,10,7,15,14,13,12,11 | 3,4,5,6 |
| 74LS688 | 20 VCC, 10 GND | 1,2–9,11–18 | 19 |
| 74LS00 | 14 VCC, 7 GND | 1,2,4,5,9,10,12,13 | 3,6,8,11 |
| 74LS08 | 14 VCC, 7 GND | 1,2,4,5,9,10 | 3,6,8 |
| ULN2003A | — | 1,2,3,4 | 16,15,14,13 |

A full device-by-device pin table is provided in `HARDWARE_DOCUMENTATION.md`.

# 9. Implementation

## 9.1 Design status

| Item | Status |
|---|---|
| System architecture | Complete (Section 6) |
| Pin-level circuit design | Complete (Section 8) |
| Component selection and power budget | Complete (Sections 7 and 9.3) |
| Schematic capture in KiCad | To Be Provided |
| Breadboard prototype | To Be Provided |
| Soldered/perfboard build | To Be Provided |
| Measurements and test results | To Be Provided |

No measurement is reported in this report that has not been taken. The entries marked *To Be Provided* are recorded so that the next stage of the project has a complete checklist.

## 9.2 Recommended assembly order

1. Mount the 7805 and verify 5.00 V before inserting any logic IC.
2. Fit decoupling capacitors and the power indicator.
3. Fit the keypad, pull-ups and 74147; verify the encoder truth table with a meter.
4. Fit the 74LS04 and verify the BCD bus for each key.
5. Fit the 7447, segment resistors and display; verify digits 1–9.
6. Fit the 74LS20, 74LS14, 555 and check for one pulse per press on an oscilloscope.
7. Fit the 74LS393 and 74LS139; verify that ~SEL0–~SEL3 advance once per press.
8. Fit the four 74LS173 registers and verify that each digit lands in the correct register.
9. Fit the DIP switches and the two 74LS688 comparators; verify ~EQ12 and ~EQ34.
10. Fit the 74LS00/74LS08 match logic and the ULN2003A output stage.
11. Fit the relay, flyback diode, buzzer and LEDs; test with a dummy load before connecting a strike.

## 9.3 Power budget

The following values are **design estimates** based on typical datasheet currents; they are not measurements.

| Load | Estimated current |
|---|---|
| Logic ICs (17 devices) | 156 mA |
| Seven-segment display (7 segments) | 63 mA |
| Relay coil | 40 mA |
| Buzzer | 30 mA |
| Status LEDs | 18 mA |
| **Total at 5 V** | **≈307 mA** |

At 0.31 A the 7805 dissipates approximately 1.0 W and requires a heatsink. A 9 V, 1 A adapter is recommended; a 9 V battery is not suitable for continuous operation.

## 9.4 Wiring practice

- Use a common 0 V rail and a separate 5 V rail; connect the two only at the regulator.
- Keep the 555 timing components close to the device; keep the trigger coupling capacitor short.
- Route the relay and buzzer currents on separate return wires to the regulator ground.
- Use IC sockets so that a damaged device can be replaced without desoldering.
- Label every net at both ends; the net names in Section 8 are the labels.

# 10. Working Principle

## 10.1 Entering a digit

When a key is pressed, the corresponding encoder input is pulled to 0 V. The 74147 outputs the active-low code of the highest-numbered key pressed; the 74LS04 inverts it to a valid BCD value. The 7447 decodes the BCD value and sinks the appropriate segment cathodes, so the digit appears on the display within a few hundred nanoseconds of the key closure and remains visible while the key is held. KEY_ACT enables the display through ~BI; when the key is released the display blanks again, so the code is not left readable on the panel.

## 10.2 Generating one clock per press

The same key closure pulls at least one ~S output low, so the 74LS20 output goes high. After the RC filter and the Schmitt buffer, KEY_DB rises cleanly. The differentiated falling edge at the 555 trigger starts a 110 ms pulse. The gated clock rises immediately at the start of that pulse and loads the selected register; at the end of the pulse the clock falls and advances the counter.

Contact bounce cannot duplicate a digit: the trigger is taken from the *edge*, and the 555 ignores further triggers for the whole 110 ms period. Releasing the key produces only a positive-going spike at the trigger, which is clamped by the timer’s internal diode and does not start a pulse.

## 10.3 Storing the digits

The counter holds the position of the next digit. Before the first press it is 0000, so ~SEL0 is low and REG1 is enabled. The rising edge of the first pulse loads digit 1 into REG1; the falling edge then increments the counter to 0001. The second press loads REG2, and so on. After the fourth pulse the counter reads 0100; Q2 (DONE) goes high, which holds the gated clock low and enables the comparison.

## 10.4 Comparing and acting

The two 74LS688 comparators continuously compare the stored code with the DIP-switch password. When all four digits are present and equal, both ~EQ outputs are low; the 74LS00 turns them into active-high EQ12 and EQ34, produces ~MATCH, and inverts it to MATCH. With DONE also high, MATCH_OK is high. The ULN2003A energises the relay and lights the green LED. If any bit differs, ~EQ12 or ~EQ34 stays high, MATCH stays low, and WRONG goes high at DONE, sounding the buzzer and lighting the red LED.

## 10.5 Timing summary

![Figure 10.1 — Key-entry timing. The contact bounces for about 1 ms; the debounced signal starts the one-shot. The register loads on the rising edge of the pulse and the counter advances on its falling edge.](images/fig_timing.png)

| Interval | Value | Set by |
|---|---|---|
| Debounce time constant | 1 ms | R10 × C4 |
| One-shot width | 110 ms | 1.1 × R11 × C5 |
| Encoder settling | < 1 µs | device propagation delay |
| Register load edge | start of one-shot | 555 rising edge |
| Counter edge | end of one-shot | 555 falling edge |
| Maximum entry rate | ≈9 digits/s | one-shot width |

# 11. Results and Testing

## 11.1 Design verification (paper)

The following values are derived from the device truth tables and are the expected behaviour of the circuit. They are not measurements.

| Check | Expected result |
|---|---|
| Idle encoder output | ~S3~S2~S1~S0 = 1111, display blank |
| Key 5 | ~S = 1010, D = 0101, display “5” |
| Key 9 | ~S = 0110, D = 1001, display “9” |
| First press | ~SEL0 low, REG1 loads |
| Fourth press | Q2 = 1, CLK inhibited, MATCH_OK enabled |
| Correct code | MATCH_OK = 1, relay energised, green LED on |
| One wrong digit | MATCH_OK = 0, WRONG = 1, buzzer on |
| Reset | All registers cleared, counter = 0, relay released |

## 11.2 Test plan

| ID | Test | Expected result | Status |
|---|---|---|---|
| T01 | 5 V rail, no load | 5.00 V ± 0.25 V | To Be Provided |
| T02 | 5 V rail, full load | 5.00 V ± 0.25 V, ripple < 100 mV | To Be Provided |
| T03 | Idle display | Blank | To Be Provided |
| T04 | Keys 1–9, one at a time | Correct digit for every key | To Be Provided |
| T05 | Encoder + inverter | D3–D0 equal the BCD of the key | To Be Provided |
| T06 | One press on the scope | One CLK_REG pulse, ≈110 ms; load on rise, count on fall | To Be Provided |
| T07 | Hold a key for 2 s | Exactly one pulse per press and release | To Be Provided |
| T08 | Four presses | Each digit in the correct register | To Be Provided |
| T09 | Correct code | Relay energised, green LED on | To Be Provided |
| T10 | Wrong fourth digit | No relay, buzzer on | To Be Provided |
| T11 | Wrong first digit | No relay after the fourth digit, buzzer on | To Be Provided |
| T12 | Fifth press | Ignored; stored code unchanged | To Be Provided |
| T13 | Reset during alarm | Alarm off, registers cleared | To Be Provided |
| T14 | Relay release time | < 20 ms after reset | To Be Provided |
| T15 | Supply current | ≈0.31 A (estimated) | To Be Provided |

## 11.3 Results

Measured results, oscilloscope captures and photographs of the assembled prototype are **To Be Provided**. The repository reserves the following locations:

- `testing/results/` — measurement sheets and oscilloscope images
- `images/hardware/` — photographs of the assembled board

No result has been inferred or simulated in place of a measurement.

# 12. Applications

- **Residential doors.** A keyless entry for a flat or a hostel room, with the code changed when tenants change.
- **Laboratory and store-room access.** A shared code for a small group, changed at the end of each semester.
- **Office cabins and lockers.** Low-cost access control where a full card system is not justified.
- **Teaching platform.** The board exposes every stage of a digital system — encoding, storage, comparison, timing — and is therefore useful as a laboratory demonstration for TEC-302.
- **Project base.** The comparator and register file can be reused for a digital combination lock with a keypad, an attendance terminal, or a simple access logger.

# 13. Limitations

1. **No zero digit.** The 74147 has inputs 1–9 only, so the keypad offers nine digits and the code space is 9^4 = 6561 rather than 10^4.
2. **Fixed four-digit length.** The counter and register file are hard-wired for four digits; a different length needs additional registers and a different decoder.
3. **Hard-wired password.** The password is set on DIP switches inside the enclosure. It can be changed, but only physically.
4. **Display shows the entry.** The digit is visible while the key is held; there is no masking of the four-digit sequence from an observer.
5. **No attempt limit.** A wrong code sounds the buzzer but does not lock the keypad after repeated attempts. This is listed as future scope.
6. **No audit trail.** The lock cannot record who entered or when.
7. **TTL power consumption.** The 74LS family draws about 0.3 A at 5 V, which is high for battery operation.
8. **Single user code.** All authorised users share one code; there are no individual credentials.
9. **Relay contacts are not monitored.** A stuck contact or a cut wire is not detected.
10. **Estimated, not measured, electrical data.** The power budget and timing values are calculated from datasheets and component tolerances; measurement is pending.

# 14. Future Scope

1. **Attempt limiter.** Add a second 74LS393 counter and a latch to disable the keypad for a fixed time after three wrong codes.
2. **Full 0–9 keypad.** Replace the 74147 with a 74C922 keypad encoder, or add a separate zero-detection path, to obtain a 10^4 code space.
3. **Changeable code without DIP access.** Store the password in an EEPROM (e.g. 28C16) and add a “change code” sequence.
4. **Entry masking.** Display a dash for each digit instead of the digit itself, or blank the display after a short delay.
5. **Audit and time-stamping.** Add a real-time clock and a small serial EEPROM to log successful and failed entries.
6. **Microcontroller upgrade.** Reimplement the same architecture on an ATmega328P or an ESP32 for a smaller board, lower power, and network logging, keeping the discrete version as a teaching reference.
7. **PCB.** Lay out the design on a two-layer PCB with a ground plane and a proper relay isolation gap.
8. **Fail-safe options.** Offer both fail-secure and fail-safe contact configurations for different door hardware.
9. **Tamper detection.** Add a case switch and a wire-loop monitor that trigger the alarm input.
10. **Low-power CMOS version.** Replace the 74LS devices with 74HC equivalents and a 3.3 V regulator for battery operation.

# 15. Conclusion

This report has presented the design of a four-digit digital door lock built from 74LS logic. The design converts key presses to BCD with a 74147 and a 74LS04, displays the digit with a 7447, stores four digits in a 74LS173 register file addressed by a 74LS393/74LS139 pair, compares the stored code with a DIP-switch password using two 74LS688 comparators, and drives a fail-secure relay, a buzzer and status LEDs through a ULN2003A. A 74LS20/74LS14/555 chain produces exactly one clean clock pulse per key press, which is the detail that separates a working lock from a circuit that registers a digit several times.

The design demonstrates the complete combinational-to-sequential design path covered in TEC-302, and it documents the electrical reasoning — polarity, drive current, debounce, power budget — that a block diagram alone does not capture. The remaining work is physical: assemble the circuit, execute the fifteen test cases in Section 11, and record the measured results and photographs in the locations reserved for them.

# 16. References

1. M. M. Mano and M. D. Ciletti, *Digital Design*, 6th ed. Pearson, 2021.
2. S. Salivahanan and S. Arivazhagan, *Digital Circuits and Design*, 5th ed. Oxford University Press, 2018.
3. R. L. Tocci, N. S. Widmer and G. L. Moss, *Digital Systems: Principles and Applications*, 10th ed. Pearson, 2007.
4. Texas Instruments, *SN74147 10-Line to 4-Line Priority Encoders* datasheet. https://www.ti.com/product/SN74147
5. Texas Instruments, *SN7447A BCD-to-Seven-Segment Decoders/Drivers* datasheet. https://www.ti.com/product/SN7447A
6. Texas Instruments, *SN74LS04 Hex Inverters* datasheet. https://www.ti.com/product/SN74LS04
7. Texas Instruments, *SN74LS173 4-Bit D-Type Registers with 3-State Outputs* datasheet. https://www.ti.com/product/SN74LS173
8. Texas Instruments, *SN74LS688 8-Bit Magnitude/Identity Comparators* datasheet. https://www.ti.com/product/SN74LS688
9. Texas Instruments, *SN74LS393 Dual 4-Bit Binary Counters* datasheet. https://www.ti.com/product/SN74LS393
10. Texas Instruments, *SN74LS139 Dual 2-Line to 4-Line Decoders/Demultiplexers* datasheet. https://www.ti.com/product/SN74LS139
11. Texas Instruments, *NE555 Precision Timers* datasheet. https://www.ti.com/product/NE555
12. Texas Instruments, *ULN2003A Darlington Transistor Arrays* datasheet. https://www.ti.com/product/ULN2003A
13. Texas Instruments, *LM7805 3-Terminal Positive Voltage Regulators* datasheet. https://www.ti.com/product/LM7805
14. Texas Instruments, *SN74LS00 Quad 2-Input Positive-NAND Gates* datasheet. https://www.ti.com/product/SN74LS00
15. Texas Instruments, *SN74LS08 Quad 2-Input Positive-AND Gates* datasheet. https://www.ti.com/product/SN74LS08
16. Texas Instruments, *SN74LS14 Hex Schmitt-Trigger Inverters* datasheet. https://www.ti.com/product/SN74LS14
17. Texas Instruments, *SN74LS20 Dual 4-Input Positive-NAND Gates* datasheet. https://www.ti.com/product/SN74LS20
18. All About Circuits, “Simple Combination Lock,” *Digital Integrated Circuits*, Chapter 7. https://www.allaboutcircuits.com/textbook/experiments/chpt-7/simple-combination-lock/
19. KiCad EDA, *KiCad 9 Documentation*. https://docs.kicad.org/

# Appendix A — Net and Connector Reference

| Net | Description | Where it appears |
|---|---|---|
| +5V | Regulated logic supply | All IC VCC pins, pull-ups, display common, relay coil |
| GND | Common return | All IC GND pins, keypad common, capacitors |
| KEY1–KEY9 | Raw key lines | Keypad to 74147 |
| ~S0–~S3 | Encoder outputs (active low) | 74147 to 74LS04 and 74LS20 |
| D0–D3 | BCD bus (active high) | 74LS04 to 7447 and 74LS173 |
| KEY_ACT | Any-key flag | 74LS20 to R10/C4 and 7447 ~BI |
| KEY_DB | Debounced key flag | 74LS14 to 74LS04 |
| CLK_REG | Load/count clock (rise = load, fall = count) | 74LS08 to 74LS393 and 74LS173 |
| DONE | Four digits stored | 74LS393 Q2 to 74LS08 and 74LS00 |
| ~SEL0–~SEL3 | Register select | 74LS139 to 74LS173 |
| ~EQ12, ~EQ34 | Pair equality (active low) | 74LS688 to 74LS00 |
| EQ12, EQ34 | Pair equality (active high) | 74LS00 gates 1–2 to gate 3 |
| ~MATCH | Match complement (active low) | 74LS00 to 74LS08 |
| MATCH | All digits equal | 74LS00 to 74LS08 |
| MATCH_OK | Unlock command | 74LS08 to ULN2003A |
| WRONG | Alarm command | 74LS08 to ULN2003A |
| RESET | Master reset | Push button to 74LS173 and 74LS393 |
