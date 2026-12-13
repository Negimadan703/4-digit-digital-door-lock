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

I am thankful to the **Department of Electronics and Communication Engineering**, Graphic Era Deemed to be University, Dehradun, for providing the laboratory facilities and the component library that made this work possible, and to the faculty of **TEC-302: Digital Electronics** for the coursework on Boolean minimisation, encoders and decoders, comparators, flip-flops, registers, counters, and logic families that this project applies.

I also thank my classmates and laboratory partners for their help during breadboard prototyping and for many useful discussions on TTL interfacing and power-supply design.

Finally, I thank my family for their constant support and encouragement.

**Madan Singh**

# Abstract

This report documents the design of a four-digit electronic door lock implemented entirely with small-scale and medium-scale integrated circuits from the 74LS TTL family. The system accepts a four-digit code from a nine-key keypad, shows each digit as it is entered on a seven-segment display, stores the four digits in a register file, compares the stored code with a hard-wired password, and releases a fail-secure relay only when the complete code matches.

The design is organised as five subsystems: input encoding, digit display, timing and control, code storage and comparison, and the output driver. A 74147 priority encoder converts the decimal key press into active-low BCD, which is corrected by a 74LS04 inverter array and used both to drive a 7447 seven-segment decoder and to feed the register file. Four 74LS173 four-bit registers, addressed in sequence by a 74LS393 counter and a 74LS139 decoder, hold one digit each. Two 74LS688 eight-bit identity comparators compare the 16-bit entered code with a 16-bit password set on DIP switches. A 74LS00/74LS08 logic block combines the two equality outputs with a “code complete” flag and drives a ULN2003A Darlington array, which operates the relay, a buzzer, and the status LEDs.

A key-press detector (74LS20) feeding an RC network, a 74LS14 Schmitt trigger and a 555 monostable generates exactly one clean load pulse per key press of approximately 110 ms, eliminating contact bounce and preventing multiple registrations of the same digit.

The report presents the problem statement, objectives, literature review, system architecture, complete pin-level circuit description, power budget, bill of materials, test plan, limitations, and future scope. The design in this report is **design-verified on paper**; physical assembly and measurement are recorded as *To Be Provided* at the time of submission.

**Keywords:** digital lock, 74147 priority encoder, 7447 seven-segment decoder, 74LS173 register, 74LS688 comparator, 555 timer, TTL, access control.
