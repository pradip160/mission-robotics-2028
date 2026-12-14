# Day 92 — Time-Aligned Odometry Error Analysis and Startup Investigation

**Project:** Mission World 2028 — ROS 2 Restaurant Delivery Robot  
**Study sessions:** 10–14 December 2026  
**Environment:** Ubuntu 24.04, ROS 2 Jazzy, Gazebo `restaurant_world`  
**Main file:** `odometry_error_analysis.py`  
**Status:** Completed the first real time-aligned displacement-error analysis and a timestamp-sensitivity test. The physical cause of the startup discrepancy is still unproven.

## Why I worked on this

On Day 91, I compared the immediate-start adaptive braking controller with my new gradual-acceleration controller. In three adaptive-controller trials I had observed an endpoint odometry discrepancy of roughly **+0.462 mm**, while the smooth-motion controller gave much smaller discrepancies in the initial comparison. I suspected the sudden startup command might contribute to wheel slip or caster-related dynamics, but I only had endpoint measurements.

My question for Day 92 was more specific: **When does that +0.462 mm discrepancy develop—at startup, during cruising, or during braking?** I wanted to answer it from recorded data rather than decide the cause by intuition.

## 1. Understanding and implementing linear interpolation

I already had two CSV recordings from the same adaptive-controller experiment:

- `ground_truth_adaptive_test1.csv`: Gazebo simulation time and X/Y ground-truth positions.
- `odometry_adaptive_test1.csv`: ROS 2 odometry time, X/Y positions and the recorded linear-velocity field.

The sources run at different recording rates, so comparing corresponding row numbers would be misleading. I learned to estimate an odometry position at a specific Gazebo timestamp using two odometry samples that surround it:

\[
x(t)=x_1+\frac{t-t_1}{t_2-t_1}(x_2-x_1)
\]

I tested the calculation with `(t1, x1) = (200.00 s, 0.100 m)` and `(t2, x2) = (200.04 s, 0.108 m)`. At `t = 200.03 s`, my function returned `0.10600000000000143 m`, which agrees with the expected **0.106 m**. The extra digits are normal floating-point representation effects.

I then wrote `find_surrounding_measurements()` to locate the two timestamps on either side of a target. A synthetic test at `100.0027 s` correctly chose `100.002` and `100.003 s`, and my two functions together returned approximately `0.1027 m`.

### Mistakes I made

My initial examples and functions had several avoidable errors:

- I typed `2000.00` instead of `200.00` and obtained a misleading but valid-looking number.
- I mixed variable names, confused multiplication with a function call, and initially omitted `return`.
- I put `return None` *inside* a search loop, causing the search to stop after its first unsuccessful comparison. I moved it after the loop.
- I learned to check `t2 > t1`, ensure the requested time is inside the interval, and not extrapolate outside the data without justification.

The central lesson was that **working Python syntax is not the same as a valid mathematical calculation**.

## 2. Inspecting the real CSV datasets

My script used `csv.DictReader` to load the files into lists of dictionaries. The initial inspection showed:

| Measurement | Gazebo ground truth | Wheel odometry |
| --- | ---: | ---: |
| Total samples | 312,893 | 5,227,725 |
| First timestamp (s) | 7060.444 | 7099.312 |
| Last timestamp (s) | 12330.603 | 12328.586 |
| Approximate recording rate | ~59 Hz | ~1,000 Hz |

The overlapping time range was **7099.312–12328.586 s**, about 87 minutes of simulation time. Most of this was not the robot's actual movement, so analysing all five million odometry samples repeatedly was unnecessary.

I used the odometry velocity field as an initial way of finding movement, with a provisional threshold of `abs(velocity) > 0.01 m/s`.

My first attempt returned zero moving samples because I had forgotten to loop through the entire odometry list; I was checking only the last value left over from the CSV-reading loop. After fixing that, I found:

- **7,320 samples** above the velocity threshold.
- First detected movement: **7124.173 s**.
- Last detected movement: **7131.492 s**.
- Interval between those detections: **7.319 s**.

The threshold-detection time is **not necessarily the exact physical start of motion**, and the first-to-last detections do not by themselves prove continuous movement.

I included one second on either side to preserve measurements before startup and after stopping:

- Window start: **7123.173 s**.
- Window end: **7132.492 s**.
- Filtered ground-truth samples: **564**.
- Filtered odometry samples: **9,320**.

One version of my filtering code accidentally produced zero odometry samples even though 7,320 moving samples had been detected. I inspected the loop and corrected it. This taught me to use existing evidence to spot contradictions in a program's output.

## 3. First alignment with an actual robot measurement

I took the first Gazebo measurement in the filtered window, at `7123.188 s`, and used my search and interpolation functions to estimate odometry at the same time.

| Measurement | Result |
| --- | ---: |
| Gazebo timestamp | 7123.188 s |
| Surrounding odometry timestamps | 7123.187 and 7123.188 s |
| Gazebo X | −1.851311887954116e−9 m |
| Interpolated odometry X | −6.587348330882988e−16 m |

Both starting positions were effectively zero. I kept the actual recorded values, rather than rounding them, as the fixed reference positions for displacement calculations.

For each subsequent Gazebo timestamp, I searched the odometry window, interpolated the odometry X coordinate, and compared **displacements from that same initial timestamp**, rather than raw absolute positions:

\[
\Delta x_{odom}(t)=x_{odom}(t)-x_{odom}(t_0)
\]

\[
\Delta x_{GT}(t)=x_{GT}(t)-x_{GT}(t_0)
\]

\[
e_{mm}(t)=1000\left[\Delta x_{odom}(t)-\Delta x_{GT}(t)\right]
\]

Positive error means odometry reports more X-axis travel than Gazebo. This comparison assumes the X directions and frames are compatible.

### Debugging the nearly one-metre false error

My first complete analysis reported **−994.372 mm** of error. Gazebo showed almost one metre of travel, but the program reported zero odometry displacement. I had used an old initial odometry position instead of recalculating and using the interpolated position on each iteration.

I did not change the error equation to force a desirable result. I printed the original odometry records and separately interpolated the final timestamp. Those checks showed that the odometry X position genuinely changed from approximately 0 to `0.994834199851447 m`. That isolated the fault to my main analysis loop. After fixing the variable use, all **564 measurements** were aligned and the result became consistent with the earlier endpoint observation.

## 4. Actual displacement-error result

At the final matched timestamp, **7132.49 s**, my calculation reported:

| Quantity | Value |
| --- | ---: |
| Gazebo displacement | 0.9943720885739992 m |
| Odometry displacement | 0.9948341998514477 m |
| **Final odometry error** | **+0.4621112774485514 mm** |
| Relative discrepancy (approximate) | **0.0465%** |

This closely matches the earlier adaptive-controller endpoint discrepancy of about **+0.462113 mm**.

I can now say that, for this recorded trial and this aligned-data calculation, **wheel odometry overestimated X displacement by about 0.462 mm**. Agreement with the earlier endpoint reading is useful validation, but does not automatically establish physical cause or submillimetre measurement accuracy across different conditions.

## 5. Tracking error through the movement

I first printed approximately every 30th aligned measurement. That revealed that the error appeared near startup and then remained close to **+0.462 mm** for most of the movement, rather than gradually growing throughout the full travel.

The coarsely sampled results also showed a much larger error just after detected startup, so I printed every available aligned sample over the first 0.6 s.

| Time relative to first velocity-threshold detection (s) | Error (mm) |
| ---: | ---: |
| −0.004 | 0.000000 |
| +0.013 | +0.927777 |
| +0.029 | +1.065406 |
| **+0.046** | **+1.123291** |
| +0.063 | +1.090269 |
| +0.079 | +0.976088 |
| +0.095 | +0.745412 |
| +0.112 | +0.454330 |
| +0.145 | +0.456540 |
| +0.343 | +0.461386 |
| +0.525 | +0.462027 |
| +0.594 | +0.462088 |

The sampled error reached a peak of **+1.123291 mm**, decreased rapidly, and then approached a persistent value near +0.462 mm. I should not assume that this is the absolute peak between samples.

I also printed both position histories near startup. For example:

| Relative time (s) | Odometry displacement (mm) | Gazebo displacement (mm) | Error (mm) |
| ---: | ---: | ---: | ---: |
| +0.046 | 7.050 | 5.926709 | +1.123291 |
| +0.112 | 16.950 | 16.495670 | +0.454330 |

Between these times, odometry reported **9.900 mm** additional forward travel, while Gazebo reported **10.568961 mm**. Thus Gazebo's displacement increased **0.668961 mm more** during that interval, reducing the error. Neither position needed to move backwards.

Across the roughly 66 ms interval, the average X velocities implied by those two displacement changes were about **0.150 m/s** (odometry) and **0.160 m/s** (Gazebo). They are interval averages, not direct instantaneous measurements.

**My interpretation:** The discrepancy is dominated by an early transient. It does not behave like a continuously accumulating wheel-odometry error during most of this trial.

## 6. Testing sensitivity to timestamp shifts

I thought the sudden 0.15 m/s startup command might be causing mechanical effects, possibly involving the driven wheels and passive caster. Before treating that explanation as established, I chose to test whether small differences in measurement time could substantially alter the early error.

I intentionally shifted the time used to *look up odometry* by −10, −5, 0, +5, and +10 milliseconds, while leaving the Gazebo positions and the initial stationary reference fixed. For every shift I searched the odometry window again, interpolated the newly requested position, and recalculated error. I restricted the maximum-absolute-error calculation to **0–0.15 s after the first detected movement**, covering nine aligned Gazebo samples.

My first implementation contained stale variables and initially counted all 564 measurements instead of just the startup window. After correcting the loops and filters, I obtained:

| Odometry lookup shift | Startup samples | Maximum absolute startup error |
| ---: | ---: | ---: |
| −10 ms | 9 | 1.045670 mm |
| **−5 ms** | **9** | **0.373291 mm** |
| 0 ms | 9 | 1.123291 mm |
| +5 ms | 9 | 1.873291 mm |
| +10 ms | 9 | 2.623291 mm |

At 0.15 m/s, shifting time by just 5 ms corresponds to approximately **0.75 mm** of travel. The results show that the reported startup transient is highly sensitive to a few milliseconds of lookup-time difference.

The −5 ms shift reduced the maximum absolute startup error relative to the unshifted calculation by approximately **67%**. **That does not prove that −5 ms is the correct offset**, that the clocks were wrong, or that the physical slip disappeared: I deliberately compared positions at different times. A timing shift can change apparent error during motion even if both datasets are correctly timestamped.

A constant small offset would also not normally explain the remaining +0.462 mm displacement discrepancy after both sources have stopped. I need to distinguish a temporary timing-sensitive difference from the persistent endpoint difference.

## 7. Hypotheses and limitations

**What the recorded data supports:**

- The adaptive-controller trial ended with approximately **+0.462111 mm** odometry overestimation along X.
- The early error was much larger, reaching **+1.123291 mm** in the sampled startup window.
- The discrepancy rapidly decreased and then stayed close to **+0.462 mm** across most of the movement.
- The transient depends strongly on the relative comparison timestamps.

**What I have not demonstrated:**

- That the passive caster caused the error.
- That the driven wheels physically slipped, or how much slip occurred.
- That gradual acceleration removes this early transient when analysed by the same pipeline.
- That a −5 ms time offset is the correct synchronization correction.
- That the velocity-threshold crossing exactly marks physical motion onset.

Other limitations: the ground-truth samples are only roughly 59–60 Hz; linear interpolation approximates position between odometry samples; the original odometry timestamps appear at millisecond precision; my current program loads millions of records in memory; and the simple linear search should eventually be replaced with a more efficient sorted-time search. I have not yet performed a formal timestamp-order/duplicate audit or a repeated, time-aligned smooth-controller comparison. The error is computed for X-axis displacement, not a complete pose-error metric.

## What I learned from debugging

1. A running script can still give an invalid result because of wrong inputs, stale variables or a misplaced loop.
2. A `return` placed inside a loop can stop a search before reaching the correct timestamp pair.
3. Each new Gazebo timestamp must trigger a *new* odometry lookup and interpolation; the initial position stays fixed.
4. A discrepancy in final output should be traced back through the raw measurements, search result, interpolation and displacement calculation.
5. Detecting movement from velocity and selecting a larger **time window** are two different operations.
6. Timestamp matching matters when investigating submillimetre motion discrepancies.
7. An early error pattern is evidence about *when* a disagreement appears, not proof of *why* it appears.
8. I should compare alternative explanations before deciding that my favourite physical hypothesis is correct.

## Day 92 conclusion

I completed a working local pipeline to compare Gazebo ground truth with wheel odometry from the **same adaptive-controller recording**. I reduced the original recordings to the movement window, aligned 564 Gazebo timestamps with odometry using interpolation, and reproduced an endpoint discrepancy of **+0.462111 mm**.

More importantly, I found that the error appears near startup: it peaks at about **+1.123 mm** in the sampled early data, then decreases and remains close to **+0.462 mm**. My timestamp-shift experiment showed that the early error is highly sensitive to millisecond-scale differences in comparison time. Neither that result nor the early transient proves a caster-wheel or wheel-slip mechanism.

I want to keep the adaptive-controller recording as my baseline and, on a future project-development day, apply the same analysis to my gradual-acceleration controller. I should compare equivalent trials with the same reference, sample window and timing conventions, and repeat the measurements before concluding that smoothing startup improves odometry agreement.

**Next study focus:** On my three days off, revise mathematics (position, velocity, acceleration and numerical methods), practise C++ independently, and revisit ROS 2/odometry concepts. Continue developing the restaurant robot during workdays rather than allowing new features to replace revision.

**Day 92 status: Completed as an analysis milestone; physical cause unresolved.**
