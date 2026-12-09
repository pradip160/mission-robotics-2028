# Day 91 — Smooth Acceleration Control and Odometry Investigation

**Project:** Mission World 2028 — ROS 2 Restaurant Delivery Robot  
**Study sessions:** 7–9 December 2026  
**Environment:** Ubuntu 24.04, ROS 2 Jazzy, Gazebo `restaurant_world`  
**Status:** Acceleration-limited controller implemented and tested. Comparison experiments and CSV loggers completed. Motion-phase error analysis remains unfinished and will continue on Day 92.

## Why I worked on this

On Day 90, I noticed that wheel odometry and Gazebo ground truth did not give exactly the same displacement. At a cruising speed of 0.15 m/s, the discrepancy was about **+0.462 mm per movement** with my adaptive braking controller. I suspected something might be happening during startup, although I did not have enough evidence to say what caused it.

I also realised that my robot could brake gradually but commanded its full cruising speed immediately at startup. Since my longer-term goal is a restaurant delivery robot capable of transporting food and soup, I wanted to improve the beginning of its motion as well as its braking. I decided to introduce gradual acceleration **into the existing system**, not start another robot project.

My research questions were:

1. Can I make the robot accelerate gradually, reach cruising speed, and brake using the controller I already have?
2. Does gradual acceleration change the agreement between wheel odometry and Gazebo ground truth?
3. Where, during startup, cruising or braking, does the remaining discrepancy actually develop?

## Part A — Building the smooth-motion controller

I copied my working adaptive distance controller to `smooth_motion_controller.py`, keeping the original as a baseline. I retained the odometry feedback, `/cmd_vel` publisher, braking decision, stopping-distance calculation, watchdog, and 50 Hz control loop.

My main parameters were:

| Parameter | Value |
| --- | ---: |
| Target distance | 1.00 m |
| Cruising speed | 0.15 m/s |
| Gentle acceleration | 0.09 m/s² |
| Gentle braking | 0.09 m/s² |
| Control interval | 0.02 s (50 Hz) |

I used the acceleration-limited command equation:

\[
v_{next}=\min(v_{cruise},v_{command}+a\Delta t)
\]

With my chosen values, each control cycle can increase the commanded velocity by:

\[
\Delta v=0.09\times0.02=0.0018\text{ m/s}
\]

The first commands should therefore be 0.0018, 0.0036, 0.0054 m/s, and so on, eventually reaching 0.15 m/s. I learned that `min()` limits the maximum command during acceleration, while `max(0.0, ...)` prevents a negative forward command during braking.

The controller's intended motion phases are:

`ACCELERATING → CRUISING → BRAKING → STOP`

I kept braking as a higher-priority decision than acceleration. If the remaining distance becomes too short, the robot should brake even if it has not reached cruising speed.

## Part B — Code mistakes and debugging

My first implementations did not work correctly. I made spelling mistakes in attribute names such as `crusie_speed` and `gental_acceleration`, confused assignment and comparison, and initially put the acceleration calculation inside a condition that was supposed to log startup only once. I also had to remove a duplicate watchdog timer and an accidental typing error.

These errors taught me an important lesson: **successful Python compilation does not prove the controller behaves correctly**. Incorrect attribute names and control-flow logic can still fail at runtime.

In my first Gazebo test, the controller repeatedly printed `ACCELERATING` while the measured and commanded velocities remained at zero. I initially suspected the ROS 2–Gazebo bridge. I checked the bridge arrangement and ran my previous adaptive braking controller. With the joint-state and command bridges working, the original controller moved correctly. I then returned to my new controller and found the acceleration update had been misplaced or omitted. I corrected it and tested again.

The working acceleration line was:

```python
self.command_speed = min(
    self.cruise_speed,
    self.command_speed + self.gentle_acceleration * self.control_dt
)
```

I needed the update to execute on every eligible control cycle, not only when `self.command_speed == 0.0`.

## Part C — Initial smooth-motion tests

Once the controller worked, I completed three initial trials. The logs showed:

- `ACCELERATING`: commands increased by about 0.0018 m/s per control update.
- `CRUISING`: the command reached and remained at 0.1500 m/s.
- `BRAKING`: commands decreased toward zero.
- `ZERO_COMMAND_SENT` or `TARGET_REACHED`: the controller stopped commanding forward motion.

All three initial trials met my **±20 mm ground-truth stopping-error criterion**. The odometry and Gazebo endpoint values were also much closer to each other than in my earlier immediate-start controller trials. At this stage, I had evidence that the software motion profile worked, but I had **not** measured payload vibration, jerk, or physical wheel slip.

## Part D — Controlled comparison: adaptive braking versus smooth motion

I then designed a more direct comparison. I kept the same robot, Gazebo world, joint-state and `/cmd_vel` bridges, odometry node, target distance, cruising speed, gentle braking, and control frequency. The main difference was the startup command:

- **Adaptive braking controller:** command 0.15 m/s immediately, then brake gradually.
- **Smooth-motion controller:** accelerate gradually at 0.09 m/s², then cruise and brake.

I ran three trials of each controller. Some trials started after a full reset, while others continued from a previous endpoint. For consecutive movements, I compared the **change in position** for each trial instead of subtracting absolute world coordinates.

I defined odometry discrepancy as:

\[
e_{odom}=(x_{odom,end}-x_{odom,start})-(x_{GT,end}-x_{GT,start})
\]

A positive value means wheel odometry reported more travel than Gazebo ground truth.

| Trial | Adaptive braking odometry discrepancy | Smooth-motion odometry discrepancy |
| --- | ---: | ---: |
| 1 | +0.462113 mm | −0.000027 mm |
| 2 | +0.462113 mm | −0.013799 mm |
| 3 | +0.462113 mm | +0.000578 mm |

The adaptive controller repeated almost the same discrepancy in all three tests. The smooth-motion controller gave **much smaller endpoint discrepancies** in this comparison. All six trials met my ±20 mm stopping tolerance. I also noticed that smaller odometry discrepancy does not necessarily mean smaller target stopping error; these are different measurements.

**My interpretation:** Gradual acceleration is associated with better agreement between wheel odometry and Gazebo ground truth under these test conditions. This supports further investigation of startup effects, but does not prove the physical cause. The endpoint readings were not yet confirmed to be perfectly time-aligned, so I should avoid making claims about micrometre-level precision.

## Part E — My caster-wheel hypothesis

I suspect startup behaviour may contribute to the original discrepancy. My robot has two driven wheels and a passive caster. When I immediately command 0.15 m/s, the driven wheels are asked to rotate quickly, while the caster responds through the robot's motion and ground contact. Perhaps caster resistance or other startup contact dynamics cause some driven-wheel rotation not to translate into the expected body displacement.

But I learned not to treat this as a proven explanation. Caster resistance **by itself** does not mean odometry will be wrong. The driven wheels and robot body could simply accelerate more slowly together. Other possible causes include driven-wheel slip, simulation contact dynamics, model assumptions, and mismatched measurement times.

I need to distinguish *when* the discrepancy develops from *what physical mechanism* produces it.

## Part F — Designing the motion-phase investigation

My next hypothesis is that, if startup is the main source of the +0.462 mm discrepancy, the cumulative error should rise during startup and remain approximately constant throughout cruising and braking. If it continues growing later, startup cannot be the whole explanation.

I chose to define the end of startup using the robot body's **ground-truth forward velocity**, rather than only the commanded velocity. My provisional criterion is to reach approximately 0.15 m/s (within 0.145–0.155 m/s) and remain there for about 0.10 seconds. These are experimental thresholds, not a universal definition.

To test the hypothesis, I need measurements with matching simulation timestamps:

`time, odometry_x, Gazebo_x, measured_velocity, motion_phase`

I cannot simply subtract row 10 in one CSV from row 10 in the other, because the two sources publish at different rates. At around 0.15 m/s, even a 1 ms timing difference can create an apparent 0.15 mm position difference.

## Part G — Building my measurement tools

I developed two CSV recording tools without modifying the robot's control or odometry algorithms:

**`ground_truth_phase_logger.py`** uses the native Gazebo pose stream, selects the pose named `restaurant_robot`, and records simulation time, X and Y positions to `ground_truth.csv`. I verified that it produced valid rows and that the position remained constant while the robot was stationary. The observed sample spacing was roughly 0.017 seconds.

**`odometry_phase_logger.py`** is a ROS2 node subscribing to `/odom`. It records timestamp, X, Y and wheel-derived forward velocity to `odometry.csv`. Initially its terminal looked silent. I added a one-time callback log and confirmed that messages were arriving. Its CSV contained high-frequency timestamped data, with near-zero stationary velocities caused by numerical noise.

I encountered coding mistakes here too, including a misspelled `self`, incorrect nested message field `msg.pose.psoe`, writing to `writer` instead of `self.writer`, and accidentally copying a motion-controller publisher into the logger's cleanup code. I corrected these and learned that a measurement node should only do the job it needs to do.

The CSV files were too large to share through chat. Instead of relying on someone else to analyse them, I decided to learn how to make a local analysis program myself.

## Part H — Beginning `odometry_error_analysis.py`

I started writing Python code using `csv.DictReader` to load both CSV datasets and convert timestamp and position strings into floating-point numbers. I learned that my ground-truth CSV has columns `time,x,y`, while my odometry CSV has `time,x,y,velocity`. I also learned why consistent dictionary keys and correct indentation matter.

The next step is **linear interpolation**. If the odometry logger records positions immediately before and after a Gazebo timestamp, I can estimate odometry position at that precise intermediate time, rather than comparing unrelated rows. I now understand why averaging two positions only works at the midpoint of the time interval. For any other point, I need to calculate what fraction of the interval has elapsed.

I have **not yet finished the interpolation code or analysed the full movement-phase CSV data**. Therefore I cannot currently say exactly whether the +0.462 mm discrepancy appears during startup, cruising, or braking.

## Another limitation I observed

My smooth-motion controller sometimes reaches `TARGET_REACHED` and commands zero while the measured wheel-derived speed is still around 0.015–0.017 m/s. This ends the command abruptly even though the earlier braking commands decrease gradually. It passed my stopping-position tests, but that does not prove the last velocity transition is ideal for carrying soup. I want to investigate that separately.

## What Day 91 taught me

1. I can improve an existing working controller without rebuilding the entire system.
2. A valid algorithm on paper still needs correct Python control flow and state updates.
3. If a controller fails, I should check the bridge, topics and known-good baseline before deciding where the fault is.
4. A controlled comparison changes one main variable and keeps other conditions as consistent as possible.
5. I must distinguish odometry-estimation error from stopping-position error.
6. Endpoint agreement alone does not establish when an error occurred or what caused it.
7. I need timestamp alignment because separate logging rates can create false apparent discrepancies.
8. I should make hypotheses, define evidence that would contradict them, and avoid declaring physical causes before testing.
9. When I do not understand the mathematics, I should ask for a proper explanation and then implement the analysis myself.

## Day 91 conclusion

I successfully implemented and validated a gradual-acceleration controller using the robot and braking system I had already built. I completed three initial smooth-motion trials and a further six-trial comparison against the adaptive braking baseline. My results suggest that the startup command profile affects odometry agreement, but **the specific motion phase and physical cause remain unresolved**.

I also built and verified the two CSV measurement loggers needed for a stronger experiment. I began the local analysis program but have not yet completed time alignment or calculated the phase-by-phase error.

**Next — Day 92:** Finish linear interpolation, implement timestamp-aligned displacement-error calculations from the CSV files, identify where the discrepancy develops, and then revisit the caster/startup hypothesis using actual evidence. I will preserve the existing controllers as baselines and continue building on my current system.
