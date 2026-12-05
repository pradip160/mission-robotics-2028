# Day 89 — Adaptive Braking Repeatability and Control Frequency

**Project:** Mission World 2028 — ROS 2 Restaurant Delivery Robot  
**Dates:** 3–5 December 2026 (continued across study sessions)  
**Setup:** Ubuntu 24.04, ROS 2 Jazzy, Gazebo `restaurant_world`  
**Status:** Controlled simulation experiments completed; causes of the remaining odometry discrepancy still need investigation.

## What I wanted to find out

On Day 88 I made my robot slow down gradually before reaching a target of 0.50 m. The first properly measured test ended about 8.70 mm short of the target. I wanted to know whether that error was random or whether my controller would repeat the same behaviour.

My questions for Day 89 were:

1. Can the robot repeatedly stop within ±20 mm of the target?
2. Why does the controller stop early even though my braking-distance equation is correct?
3. Does changing the control frequency from 10 Hz to 50 Hz reduce the error?

I kept the same robot, environment, target, cruise velocity and braking strength. I changed the control frequency only after collecting the baseline trials.

## Controller and experimental settings

| Parameter | 10 Hz baseline | 50 Hz experiment |
| --- | ---: | ---: |
| Target movement | 0.500 m | 0.500 m |
| Cruising speed | 0.200 m/s | 0.200 m/s |
| Gentle deceleration parameter | 0.090 m/s² | 0.090 m/s² |
| Control interval (`dt`) | 0.100 s | 0.020 s |
| Velocity-command reduction per braking update | 0.0090 m/s | 0.0018 m/s |
| Allowed ground-truth stopping error | ±20 mm | ±20 mm |

My adaptive controller reads `/odom`, calculates the remaining distance, estimates stopping distance from `v²/(2a)`, and changes to a latched `BRAKING` state when braking becomes necessary. It then decreases its commanded forward velocity each control cycle and sends the new command on `/cmd_vel`.

I compare the robot's displacement with Gazebo's `restaurant_robot` world pose, not just with the odometry reading. For consecutive trials without a simulation reset, I calculate **final world X minus starting world X**, because the absolute world position is not the movement during one trial.

## Part A — Three repeatability trials at 10 Hz

I did three trials with `dt = 0.10 s` and unchanged parameters. For Trial 2 I continued from Trial 1's endpoint without restarting the Gazebo world; for Trial 3 I reset Gazebo and odometry again.

| Trial | Initial Gazebo X (m) | Final Gazebo X (m) | Actual movement (m) | Ground-truth error (mm) |
| --- | ---: | ---: | ---: | ---: |
| 1 | ~0.000000 | 0.491457965 | 0.491457967 | −8.542 |
| 2 | 0.491457965 | 0.982542947 | 0.491084982 | −8.915 |
| 3 | ~0.000000 | 0.491228965 | 0.491228967 | −8.771 |

Every trial finished in the `ZERO_COMMAND_SENT` state and passed the ±20 mm criterion.

**10 Hz results:**

- Mean signed ground-truth stopping error: **−8.743 mm**.
- Sample standard deviation of signed errors: **0.188 mm**.
- Range of the errors: **0.373 mm**.
- Success within the predefined tolerance: **3 out of 3**.

I noticed that all three errors were negative and very similar. This suggested a systematic early-stopping bias rather than only random variation.

## Part B — I added a log at the moment braking starts

At first I was thinking of a complicated way to record the braking-start measurement. Then I realised I could use the `self.braking_started` flag that the controller already has.

I added this inside the braking branch, **before** setting `self.braking_started = True`:

```python
if not self.braking_started:
    self.get_logger().info(
        '\n===== BRAKING STARTED ====='
        f'\nDistance travelled: {distance_travelled:.6f} m'
        f'\nRemaining distance: {distance_remaining:.6f} m'
        f'\nMeasured velocity: {self.current_velocity:.6f} m/s'
        f'\nStopping distance: {stopping_distance:.6f} m'
    )

self.braking_started = True
```

This logged the first braking decision once, rather than repeating it at every callback.

One 10 Hz test recorded:

```text
Distance travelled: 0.279600 m
Remaining distance: 0.220400 m
Measured velocity: 0.200000 m/s
Stopping distance: 0.222222 m
```

The theoretical braking-start point from the continuous equation is `0.500000 − 0.222222 = 0.277778 m`. My controller first detected the condition at `0.279600 m`, about 1.822 mm later, because it only checked at fixed time intervals.

I also compared the continuous equation with my discrete velocity commands. At 10 Hz, the nonzero braking commands were approximately:

```text
0.191, 0.182, 0.173, ... , 0.011, 0.002 m/s
```

If the robot follows each command immediately and holds it for 0.10 s, the predicted distance during these 22 nonzero command intervals is:

```text
0.10 × (0.191 + 0.182 + ... + 0.002) = 0.2123 m
```

At the start of braking, `0.2204 m` remained. The model therefore predicts `0.2204 − 0.2123 = 0.0081 m` remaining after the braking ramp. The controller actually reported about **0.0078 m** remaining when it sent zero speed. These were close.

**My interpretation:** The controller estimates a continuous stopping distance but applies a stepped velocity-command profile. That difference is a plausible explanation for much of the early stop. This calculation is an approximation, not an independent measurement of Gazebo's physical acceleration.

## Part C — Experiment with a faster 50 Hz controller

I made a backup of the 10 Hz controller and changed the interval to `0.02 s`. I used the same value in the control timer and the velocity-command decrement:

```python
self.control_dt = 0.02

self.control_timer = self.create_timer(
    self.control_dt,
    self.control_callback
)

# During BRAKING
self.command_speed = max(
    0.0,
    self.command_speed - self.gentle_braking * self.control_dt
)
```

The watchdog remained separate. I did not change the target distance, cruising speed or braking parameter.

Before testing, `ros2 topic hz /odom` reported approximately **1,000 messages per second**. This was above my 50 Hz controller rate, although topic frequency alone does not prove sensor accuracy or precise timing.

At 50 Hz, the command decrement is `0.09 × 0.02 = 0.0018 m/s` per update. This makes smaller steps than the 10 Hz controller.

### 50 Hz trial results

| Trial | Initial Gazebo X (m) | Final Gazebo X (m) | Actual movement (m) | Ground-truth error (mm) |
| --- | ---: | ---: | ---: | ---: |
| 1 | ~0.000000 | 0.499150402 | 0.499150404 | −0.850 |
| 2 | ~0.000000 | 0.499145802 | 0.499145804 | −0.854 |
| 3 | 0.499145802 | 0.998297227 | 0.499151425 | −0.849 |

For Trial 3 I continued from Trial 2's position rather than resetting Gazebo. I used the reported cumulative world X of **0.998297227 m** as Trial 3's final position. **Data-check note:** I originally described this reading near the beginning of my Trial 3 notes; I should verify its measurement time if I review the raw experiment record. The Trial 3 error and three-trial statistics assume it is the post-trial value.

The final logs showed the controller entering `BRAKING` and then `TARGET_REACHED`, rather than stopping with several millimetres remaining under `ZERO_COMMAND_SENT`.

For Trial 2, braking began with:

```text
Distance travelled: 0.279800 m
Remaining distance: 0.220200 m
Measured velocity: 0.200000 m/s
Stopping distance: 0.222222 m
First commanded braking velocity: 0.1982 m/s
```

**50 Hz results (with the Trial 3 measurement assumption above):**

- Mean signed ground-truth stopping error: **−0.851 mm**.
- Sample standard deviation: **0.003 mm**.
- All three results were within ±20 mm.

## Part D — Comparison and conclusions

| Metric | 10 Hz | 50 Hz |
| --- | ---: | ---: |
| Mean signed ground-truth error | −8.743 mm | −0.851 mm |
| Mean absolute error | 8.743 mm | 0.851 mm |
| Sample standard deviation | 0.188 mm | 0.003 mm |
| Trials inside ±20 mm | 3/3 | 3/3 |

In these specific Gazebo trials, the mean absolute stopping error fell by approximately **90.3%** when I increased the control frequency from 10 Hz to 50 Hz.

The discrete-speed model also became much closer to the continuous braking-distance prediction:

```text
Continuous-model braking distance (0.20 m/s, 0.09 m/s²): ~0.222222 m
10 Hz stepped-command estimate:                           ~0.212300 m
50 Hz stepped-command estimate:                           ~0.220224 m
```

**What I have demonstrated:**

- My adaptive braking controller can gradually decrease commanded velocity and the odometry-reported speed.
- All tested approaches met the preset ±20 mm stopping criterion.
- In the tested simulation, the 50 Hz configuration stopped much closer to the target than the 10 Hz configuration.
- Saving the initial and final world poses prevents me from confusing absolute position with displacement.
- Simple logging of the first transition to `BRAKING` gave me enough data to investigate the stopping bias.

**What I have not demonstrated:**

- I have not measured actual body acceleration independently of wheel odometry.
- I have not tested food-tray vibration, soup spilling, jerk, obstacles, different surfaces or physical robot hardware.
- Three simulation trials per configuration are not enough to claim general reliability.
- I have not identified the root cause of the roughly **0.85 mm odometry-versus-ground-truth discrepancy** at 0.50 m.
- I have not proved that control frequency alone explains every part of the observed improvement; brake-trigger timing and the controller's `TARGET_REACHED` condition also matter.

## Mistakes and lessons I want to remember

1. **Do not assume an accurate final odometry position is the same as physical ground truth.** In my 50 Hz tests odometry reached about 0.5000 m, but Gazebo indicated about 0.49915 m of actual displacement.
2. **Do not confuse continuous mathematical models with discrete code.** My algorithm follows the same general braking concept, but its discrete commands introduce different movement behaviour.
3. **Make predictions before changing code.** I predicted the smaller 50 Hz velocity steps would reduce the early-stop bias, then tested it.
4. **Change one experimental variable at a time.** I preserved the same target, cruise speed, deceleration and robot model when comparing 10 Hz with 50 Hz.
5. **Keep raw measurements and their context.** Record initial positions, final positions and whether the simulation was reset. Confirm when each measurement was taken.
6. **An experiment can pass its tolerance but still reveal a defect or limitation worth investigating.** Both controller versions passed ±20 mm, yet their stopping errors were different.

## Next task — Day 90

I will investigate whether odometry overestimation grows with distance. I plan to test a 1.00 m movement with the existing 50 Hz controller and compare odometry displacement against Gazebo ground truth. Before changing any wheel parameters, I want evidence about whether the error is a fixed offset or a distance-dependent bias.

**Research cycle:** Understand → Derive → Implement → Experiment → Analyse → Improve → Document.
