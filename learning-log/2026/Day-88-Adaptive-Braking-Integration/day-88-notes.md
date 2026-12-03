# Day 88 — Adaptive Braking Integration in ROS 2 and Gazebo

**Project:** Mission World 2028 — ROS 2 Restaurant Delivery Robot  
**Date:** 2 December 2026  
**Environment:** Ubuntu 24.04, ROS 2 Jazzy, Gazebo (`restaurant_world`)  
**Status:** First successful adaptive-braking demonstration and ground-truth endpoint validation; repeatability and payload-stability performance remain untested.

## 1. Research question

Can the existing closed-loop distance controller be extended to reduce velocity gradually before a 0.50 m destination, while keeping endpoint error within ±0.02 m in Gazebo?

This follows Day 87, when a simple distance controller commanded a fixed forward speed until the odometry target was reached and then commanded zero speed. Day 88 tests a *gradual braking command profile* triggered using measured odometry velocity and remaining distance.

## 2. Experimental configuration

| Parameter | Value |
|---|---:|
| Target forward displacement | 0.500 m |
| Cruise command | 0.200 m/s |
| Nominal braking magnitude | 0.090 m/s² |
| Control-loop interval | 0.100 s (10 Hz) |
| Odometry timeout | 0.50 s |
| Predefined endpoint tolerance | ±0.020 m |
| Velocity command topic | `/cmd_vel` (`geometry_msgs/msg/Twist`) |
| Feedback topic | `/odom` (`nav_msgs/msg/Odometry`) |
| ROS 2 node | `adaptive_distance_controller` |

Braking distance is estimated from measured odometry speed:

\[
d_{\mathrm{stop}} = \frac{v_{\mathrm{measured}}^2}{2 a}
\]

At 0.200 m/s and 0.090 m/s², the ideal stopping distance is approximately **0.2222 m**. If already cruising at that speed and following the ideal model, braking should begin near 0.2778 m traveled on a 0.50 m approach. The controller implements state memory, so it does not revert to cruising once braking starts.

For each 0.10 s timer tick in the braking phase, commanded speed is decreased by 0.009 m/s:

```python
self.command_speed = max(
    0.0,
    self.command_speed - self.gentle_braking * 0.10
)
```

The command profile is a discrete deceleration ramp. The trigger uses live odometry, but the deceleration itself is command-based; **this does not by itself establish closed-loop tracking of acceleration**.

## 3. Implementation and debugging history

The experimental script was developed separately from the Day 87 baseline:

`projects/ros2-restaurant-delivery-robot/ros2_ws/src/restaurant_robot_status/restaurant_robot_status/adaptive_distance_controller.py`

Changes implemented or corrected during the session:

1. Obtained current X position and measured longitudinal velocity from `/odom`.
2. Calculated target-relative remaining distance and ideal braking distance.
3. Added `CONTINUE`, `BRAKING`, `TARGET_REACHED`, and `ZERO_COMMAND_SENT` reporting states.
4. Added persistent `self.braking_started` memory in `__init__`, rather than resetting it on every odometry callback.
5. Separated measurement collection in `odom_callback()` from control decisions in `control_callback()`.
6. Registered `control_callback()` with a **10 Hz timer**, initially missing from `__init__`.
7. Preserved a watchdog that commands zero velocity when odometry is absent or stale.
8. Corrected naming/runtime errors (including `gentle_braking`, `distance_remaining`, `cruise_speed`, and use of `AdaptiveDistanceController()` in `main()`).

**Important troubleshooting observation:** Several early runs logged `[distance_controller]` with `CONTINUE` → `TARGET_REACHED`, indicating the **old baseline node** was executing, not the adaptive node. These runs cannot be counted as adaptive-braking failures. After code/launch debugging, logs showed `[adaptive_distance_controller]` and `BRAKING`, confirming the intended node ran. The exact contribution of ROS environment sourcing versus launching the wrong process was **not conclusively established**; sourcing a workspace does not reload an already-running Python process.

## 4. Final controlled experiment — observations

Gazebo and the custom odometry node were restarted before this run. Ground-truth initial robot pose was measured before movement.

### Initial pose (Gazebo, `restaurant_robot`)

```text
x_initial = -1.8564234683797023e-09 m
y_initial =  1.5365190253385681e-11 m
```

Initial odometry X was reported as approximately 0 m.

### Sample of braking logs (final six control updates)

| Measured velocity (m/s) | Commanded velocity (m/s) | Remaining distance (m) | State |
|---:|---:|---:|---|
| 0.0470 | 0.0380 | 0.0179 | BRAKING |
| 0.0380 | 0.0290 | 0.0141 | BRAKING |
| 0.0290 | 0.0200 | 0.0112 | BRAKING |
| 0.0200 | 0.0110 | 0.0092 | BRAKING |
| 0.0110 | 0.0020 | 0.0081 | BRAKING |
| 0.0020 | 0.0000 | 0.0079 | ZERO_COMMAND_SENT |

The observed 0.009 m/s drop over approximately 0.10 s between successive odometry readings is consistent with a nominal measured deceleration of **−0.09 m/s²** over those samples. This is odometry-reported velocity, not independent ground-truth velocity. The controller's final log reports **7.9 mm remaining when zero velocity was commanded**; that is not automatically the final physical position.

### Final pose (Gazebo, `restaurant_robot`)

```text
x_final = 0.49130496545341512 m
y_final = 3.4666618553333641e-07 m
```

Final custom odometry X: **0.4921 m** (reported to four decimal places).

## 5. Ground-truth calculations

World-coordinate displacement in X:

\[
\begin{aligned}
\Delta x &= x_{\mathrm{final}}-x_{\mathrm{initial}}\\
&=0.49130496545341512-(-0.00000000185642346838)\\
&=\mathbf{0.4913049673098386\ m}
\end{aligned}
\]

Signed endpoint error relative to the 0.500 m target:

\[
\begin{aligned}
e_x &= \Delta x-0.500000\\
&=\mathbf{-0.0086950326901614\ m}\\
&=\mathbf{-8.695\ mm}
\end{aligned}
\]

**Interpretation:** The robot stopped about **8.70 mm short** of the target along world X, satisfying the preset ±20 mm tolerance.

Odometry displacement minus ground-truth displacement, assuming the initial odometry X was zero:

\[
0.4921-0.4913049673\approx \mathbf{+0.0007950\ m}=\mathbf{+0.795\ mm}
\]

This reflects the reported precision of the final odometry value and is a **single-trial discrepancy**, not an established sensor-accuracy statistic.

### Experimental outcome

| Criterion | Outcome |
|---|---|
| Correct adaptive node observed | **PASS** — `[adaptive_distance_controller]` |
| Braking state entered | **PASS** — multiple `BRAKING` logs |
| Commanded speed gradually decreased | **PASS** — 0.009 m/s decrements (until final clamp) |
| Odometry-reported speed decreased | **PASS** — near-matching trend in supplied logs |
| Controller issued zero command | **PASS** — `ZERO_COMMAND_SENT` |
| Final physical endpoint within ±20 mm | **PASS** — −8.70 mm in Gazebo X |
| Repeatability across controlled trials | **NOT TESTED** |
| Ground-truth acceleration profile | **NOT MEASURED** |
| Vibration, slosh, or payload stability | **NOT TESTED** |

## 6. Limitations and research interpretation

- **Stopping short:** The controller marks `self.finished = True` when commanded speed reaches zero even if `distance_remaining > 0`. In the final run, the command reached zero with about 7.9 mm remaining. This control objective differs from *reaching the exact position*.
- **Trigger vs execution:** Braking is triggered by the ideal stopping-distance calculation using measured odometry speed; the subsequent velocity reduction is a fixed command ramp. The measured physical deceleration may differ in other environments.
- **Timing:** Multiplication by a fixed 0.10 s assumes the timer executes on schedule. A future version should consider measured elapsed time.
- **Idealized simulation:** No evidence yet under wheel slip, variable friction, odometry interruption, wheel loads, or moving obstacles.
- **No payload metric:** It is not yet justified to claim the gradual commands protect food or prevent soup spilling. That requires a payload vibration/acceleration or spill proxy experiment.
- **Comparison caveat:** The Day 87 baseline used 0.05 m/s while this trial used 0.20 m/s. Their endpoint errors cannot be interpreted as a fair head-to-head algorithm comparison without matching the test conditions.
- **Limited statistics:** One cleanly reset trial with initial and final Gazebo ground truth cannot establish repeatability or confidence intervals.

## 7. Research conclusion

**Demonstrated:** In the reset Gazebo experiment, the adaptive controller entered a persistent braking state, reduced velocity commands in approximately 0.009 m/s steps at 10 Hz, and the custom odometry velocity reports decreased correspondingly. The final Gazebo X displacement was **0.4913049673 m** for a **0.500 m** goal: **−8.70 mm signed endpoint error**, inside ±20 mm.

**Not yet demonstrated:** Repeatability across independent trials; independently verified acceleration profile; improvement over a speed-matched baseline; reduced vibration or safe soup transport.

This is a successful initial integration test, not a completed payload-stability study.

## 8. Next day — Day 89: Braking repeatability and endpoint accuracy

Run **three independent trials** of the current adaptive controller without tuning parameters between trials. For each trial:

1. Bring Gazebo and odometry to a known stationary starting condition; verify no competing `/cmd_vel` publishers.
2. Record initial Gazebo world X and initial odometry X.
3. Launch the adaptive controller and capture the transition into `BRAKING` and `ZERO_COMMAND_SENT`.
4. Allow the robot to settle, then record final Gazebo world X, final odometry X, and final remaining distance.
5. Compute signed ground-truth error for *that trial* as `(world_x_final - world_x_initial) - 0.500`.
6. Record any deviations, abnormal state transitions, stale odometry or unexpected motion. Keep failed tests in the notes rather than excluding them.

Trial template:

| Trial | World X start (m) | World X end (m) | GT distance (m) | Signed error (mm) | Odom end−start (m) | Final state | Notes |
|---|---:|---:|---:|---:|---:|---|---|
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |

After three trials, report **mean signed error**, **mean absolute error**, **maximum absolute error**, **sample standard deviation** (where meaningful for n=3), and whether all trials were within ±20 mm. Three trials are an exploratory repeatability check, **not** a statistically conclusive reliability claim.

**Do not overwrite `distance_controller.py`. Keep Day 87 as the baseline, and make no tuning changes during the three-trial Day 89 series.**
