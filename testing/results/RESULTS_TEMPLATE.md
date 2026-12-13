# Results Record

Copy this file to `RESULTS.md` and fill one row per test. Do not delete the “Expected” column:
it is what makes the record auditable.

- Project: 4-Digit Digital Door Lock (design revision v2)
- Board serial: __________
- Build date: __________
- Tested by: __________
- Instruments: __________
- Ambient temperature: __________ °C

| ID | Expected | Measured | Instrument / range | Pass | Notes |
|---|---|---|---|---|---|
| T01 | 4.75–5.25 V, no load | | | | |
| T02 | 4.75–5.25 V, ripple < 100 mV | | | | |
| T03 | Display blank | | | | |
| T04 | Keys 1–9 show 1–9 | | | | |
| T05 | D3–D0 = BCD of the key | | | | |
| T06 | 99–121 ms pulse | | | | |
| T07 | One pulse per press | | | | |
| T08 | Digit *n* in register *n* | | | | |
| T09 | Relay on, green LED on | | | | |
| T10 | No relay, alarm on | | | | |
| T11 | No relay, alarm on | | | | |
| T12 | Code unchanged | | | | |
| T13 | Alarm cleared, registers 0000 | | | | |
| T14 | Release < 20 ms | | | | |
| T15 | 0.25–0.40 A | | | | |

## Deviations

Record any change from the documented design here, with the reason and the affected
documents.

| Date | Change | Reason | Documents updated |
|---|---|---|---|
| | | | |

## Sign-off

| Role | Name | Signature | Date |
|---|---|---|---|
| Tested by | | | |
| Verified by | | | |
