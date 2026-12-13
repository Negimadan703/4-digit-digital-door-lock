# Test Results

**Status: To Be Provided.**

This folder is reserved for the measured results of the fifteen tests in
[`../TEST_PLAN.md`](../TEST_PLAN.md). The v2 design has been documented and reviewed but not
yet assembled, so there are no measurements to publish.

## What goes here

| File | Contents |
|---|---|
| `RESULTS.md` | Completed copy of [`RESULTS_TEMPLATE.md`](RESULTS_TEMPLATE.md) |
| `T06_oneshot.png` | Oscilloscope capture, 555 output pulse |
| `T07_hold.png` | Oscilloscope capture, key held for 2 s |
| `T14_release.png` | Oscilloscope capture, relay coil and contact |
| `board_top.jpg`, `board_bottom.jpg` | Photographs of the assembled board |

Use the test ID at the start of every filename so the report can reference the evidence
directly.

## Rules for recording

1. Write the measured value, not the expected value. If a test fails, record the failure.
2. Note the instrument and its range (for example “DMM, 20 V DC, ±0.05 V”).
3. Note the ambient temperature for T01, T02 and T15.
4. Never overwrite a failed result with a later passing one; add a second row with a note.
5. Keep the raw oscilloscope screenshots, not only redrawn plots.
