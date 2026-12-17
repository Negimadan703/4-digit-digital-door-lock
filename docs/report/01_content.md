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
| Number of codes | 9⁴ = 6561 |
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

![Figure 6.1 — v2 system architecture. The data path runs from the keypad to the relay; the control path generates the load pulse and the register-select signals.](../../images/fig_architecture.png)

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

![Figure 6.2 — Operation flowchart. A wrong code produces the alarm state until the reset button is pressed.](../../images/fig_flowchart.png)
