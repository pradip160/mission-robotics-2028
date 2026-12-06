# Day 90 — Odometry Accuracy Investigation

**Project:** Mission World 2028 — ROS 2 Restaurant Delivery Robot  
**Study period:** December 2026  
**Environment:** Ubuntu 24.04, ROS 2 Jazzy, Gazebo (`restaurant_world`)  
**Research status:** Initial distance, episode and speed experiments complete. Motion-phase cause is **not yet established**.

## My research question

After validating my 50 Hz adaptive braking controller, I noticed that wheel-based odometry reported slightly more forward travel than Gazebo's independent robot world position. I wanted to find out whether this discrepancy grows with **distance**, appears with each **start–stop episode**, or changes with **speed**. I am not trying to remove the error by guessing new wheel parameters. I want to understand it first.

I used these definitions:

```text
odom_displacement = odom_final_x − odom_initial_x
GT_displacement   = gazebo_final_x − gazebo_initial_x
odom_error        = odom_displacement − GT_displacement
stop_error        = GT_displacement − target_distance
```

A positive odometry error means the wheel-based estimator reports **more** travel than the simulated robot base actually made. This is different from an error in stopping at the requested target.

## Existing experimental setup

- Differential-drive robot in Gazebo, with two driven wheels and one passive caster.
- Odometry from wheel-joint angles, using wheel radius `0.10 m` and wheel separation `0.60 m`.
- Gazebo SDF uses the same nominal wheel radius and separation.
- Controller normally runs at **50 Hz** (`control_dt = 0.02 s`), with `gentle_braking = 0.09 m/s²`.
- I measured world X from the `restaurant_robot` entry in `/world/restaurant_world/dynamic_pose/info`.
- For each movement, I used the **difference between final and initial positions**, rather than mistaking cumulative world X for the travelled distance.

## Part A — Does the discrepancy grow with distance?

At a cruise command of `0.20 m/s`, I tested different target distances. I predicted that if the error were proportional to travel distance, about `+0.85 mm` over 0.50 m should become roughly `+1.70 mm` over 1 m and `+3.40 mm` over 2 m.

| Target | Relevant evidence | Odometry discrepancy |
|---|---|---:|
| 0.50 m | Earlier 50 Hz runs | ~+0.85 mm |
| 1.00 m | GT X `0.99915682702790076 m`; odom logged only approximately `1.000 m` | ~+0.84 mm, **approximate** |
| 2.00 m | Odom X `1.99979339984375 m`; GT X `1.9989268550540944 m`; GT start near `−1.8564e−9 m` | **+0.866543 mm** |

The results did not fit a simple distance-proportional error model. I suspected a startup or stopping effect, but those were hypotheses, not established causes.

## Part B — Consecutive movements without restarting odometry

I kept Gazebo and the odometry node running after the 2 m experiment. I restarted only the completed controller to command successive **relative** 1 m movements.

**Next 1 m movement:**

```text
Odom: 1.99979339984375 → 2.9998631998879794 m
GT:   1.9989268550540944 → 2.998131277127368 m
New odometry discrepancy ≈ +0.865378 mm
```

**Following 1 m movement:**

```text
Odom: 2.9998631998879794 → 3.9999671998595114 m
GT:   2.998131277127368 → 3.9973693012288578 m
New odometry discrepancy ≈ +0.865976 mm
```

| Motion episode | Approximate discrepancy added |
|---|---:|
| Initial 2 m movement | +0.866543 mm |
| Subsequent 1 m movement | +0.865378 mm |
| Subsequent 1 m movement | +0.865976 mm |

I observed a new discrepancy of approximately **0.866 mm each movement episode**, including while the simulation and odometry process stayed active. This made a one-time Gazebo startup offset less convincing as the sole explanation. It did **not** tell me whether the additional difference occurred during initial acceleration, cruising, braking, or due to timing differences.

One `ros2 topic echo` invocation displayed `A message was lost!!!`. That warning belongs to the echo subscriber and is not, by itself, proof that the odometry node lost updates.

## Part C — Does cruising speed affect the discrepancy?

I kept the 1 m target, 50 Hz control rate, and `0.09 m/s²` braking parameter, then tested different cruising speeds, resetting the initial conditions between these speed tests.

| Cruise speed | Final odometry X | Final GT X | Approximate odometry discrepancy |
|---|---:|---:|---:|
| 0.10 m/s | `0.999863599910426` | `0.99967295352194563` | **+0.190645 mm** |
| 0.15 m/s | `0.9991127998516626` | `0.99865068726039341` | **+0.462111 mm** |
| 0.20 m/s | ≈`1.000`, rounded | `0.99915682702790076` | **~+0.843 mm**, less precise |

Before the 0.10 m/s trial, I predicted the discrepancy would remain nearly unchanged. I was wrong: the result was much smaller. I then predicted the 0.15 m/s result would be closer to a **quadratic** than a **linear** speed model. Using the earlier ~0.8665 mm reference at 0.20 m/s:

- Linear prediction for 0.15 m/s: ~**0.650 mm**.
- Quadratic prediction for 0.15 m/s: ~**0.487 mm**.
- Measured discrepancy: **0.462 mm**.

The quadratic prediction was closer, but I have only tested a few speeds. I cannot claim the error follows a physical square-law, and changing cruise speed also changes acceleration and braking behaviour. The experiments suggest **speed dependence**, but not the mechanism.

## Part D — My proposed motion-phase investigation

I identified three possible phases:

1. **Startup:** Does wheel-derived motion differ from the robot's actual base movement just after starting? Does the robot immediately attain its commanded velocity? Could the passive caster affect the initial dynamics?
2. **Braking:** Does the difference grow when the driven wheels slow? Is there wheel slip or another effect during deceleration?
3. **Cruising:** Does the error continue to accumulate at approximately constant speed?

I chose to examine **startup first**, then braking, and cruising last. I learned to distinguish a slow response to a commanded velocity from a true odometry error: a robot can accelerate slowly while its odometry remains accurate if estimated and actual displacement agree.

A useful **hypothetical** signature of a startup-associated offset would be a near-zero error before motion, +0.8 mm shortly after moving, and roughly +0.8 mm through cruising. I have **not yet measured** that sequence in my robot.

## Part E — Measurement tools and current limitation

I used ROS2's bridge to inspect Gazebo's dynamic pose stream as `tf2_msgs/msg/TFMessage`. The pose coordinates were visible, but the reported transforms had empty frame names and zero timestamp fields. I cannot reliably match a named robot or align submillimetre odometry measurements using those bridged fields alone.

The native Gazebo pose stream contains the robot name and its message header; my existing `ground_truth_motion_diagnostic.py` already reads native Gazebo JSON. An appropriately time-aligned diagnostic is still needed if I want to know **when** the discrepancy appears. Measurement time must be accounted for: at 0.20 m/s, a 5 ms mismatch represents 1 mm of motion.

**Not demonstrated yet:** phase-specific error; wheel slip; caster causality; an odometry integration defect; an independently measured continuous physical acceleration profile.

## What I learned

- I should make predictions *before* seeing outcomes and revise hypotheses when the evidence disagrees.
- I must separate **stopping error** from **odometry estimation error**.
- A similar error at different distances and a repeated error per movement episode suggest different mechanisms.
- Correlation with cruising speed does not identify the mechanism by itself.
- I should decide what measurement would support or contradict a hypothesis before building another logger.
- I challenged a teaching workflow that made me too dependent on step-by-step instructions. I want to own the reasoning and design, while using mentoring to test and improve my decisions.

## Day 90 conclusion and next step

My experiments suggest that, under these Gazebo conditions, odometry discrepancy is related to **individual movement episodes** and varies with **cruising speed**. Its cause is not yet known. I have enough evidence to motivate an improved startup profile, but not enough to call startup slip the proven explanation.

**Day 91 direction:** Preserve my existing working 50 Hz adaptive braking controller as a baseline, and extend a **copy** with gradual commanded acceleration. This improves payload-aware motion while providing a controlled comparison of abrupt versus limited acceleration. I am improving an existing robot, not restarting the project.
