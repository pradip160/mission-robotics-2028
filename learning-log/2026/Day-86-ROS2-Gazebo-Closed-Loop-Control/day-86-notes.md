# Day 86 — ROS2–Gazebo Validation and Closed-Loop Control Research

**Mission:** Mission World 2028 — Embodied Robotics
**Dates:** 28–30 November 2026
**Project:** ROS2 Jazzy + Gazebo Restaurant Delivery Robot
**Previous log:** Day 85 — Autonomous Braking Research Review
**Status:** Velocity and odometry integration verified. Automatic distance control not yet implemented.

---

## 1. Research objective

The objective was to investigate why the restaurant robot did not travel the expected distance when given a numerical velocity command.

During the investigation, I realised that I was confusing **velocity commands with distance commands**.

A command such as:

```python
linear.x = 0.5
angular.z = 0.5
```

means:

- Move forward at 0.5 m/s.
- Rotate at 0.5 rad/s.

It does not mean travel 0.5 metres.

The resulting displacement depends on velocity, elapsed time, and physical motion.

For constant straight-line velocity:

[
d=vt
]

For simultaneous constant linear and angular velocities, the ideal turning radius is:

[
R=\frac{v}{\omega}
]

At (v=0.5) m/s and (\omega=0.5) rad/s:

[
R=1.0\text{ m}
]

This clarified that reaching a particular distance requires a controller that uses feedback to decide when to stop.

---

## 2. ROS2–Gazebo bridge verification

I verified the existing ROS2–Gazebo communication instead of modifying code without evidence.

### ROS2 topic

Command:

```bash
ros2 topic info /cmd_vel -v
```

Observed subscriber:

```text
Node name: ros_gz_bridge
```

### Gazebo topic

Command:

```bash
gz topic -i -t /cmd_vel
```

Observed:

```text
Publishers: gz.msgs.Twist
Subscribers: gz.msgs.Twist
```

This confirmed that communication endpoints existed.

However, endpoint discovery alone did not prove message delivery.

### Controlled message experiment

I monitored:

```bash
gz topic -e -t /cmd_vel
```

Then published a ROS2 velocity command.

Gazebo displayed the corresponding Twist message.

I subsequently sent a nonzero command and observed the robot moving.

After sending a zero-velocity command, the robot stopped.

### Result

**Verified communication path:**

```text
ROS2 /cmd_vel
      |
      v
ros_gz_bridge
      |
      v
Gazebo /cmd_vel
      |
      v
DiffDrive plugin
      |
      v
Robot movement
```

### Research lesson

Seeing publishers and subscribers is not the same as verifying communication.

Whenever possible, send a known test input and observe the resulting output.

This is an important debugging habit.

---

## 3. Review of existing odometry node

I reviewed my existing `odometry_node.py`.

The node:

- Subscribes to wheel JointState messages.
- Calculates left and right wheel displacement.
- Estimates linear and angular velocity.
- Integrates robot position and heading.
- Publishes `/odom`.
- Broadcasts the `odom → base_link` transform.

### Mathematical model

Wheel displacement:

[
\Delta s_L=r\Delta\phi_L
]

[
\Delta s_R=r\Delta\phi_R
]

Linear displacement:

[
\Delta s=\frac{\Delta s_R+\Delta s_L}{2}
]

Angular displacement:

[
\Delta\theta=\frac{\Delta s_R-\Delta s_L}{L}
]

Linear velocity:

[
v=\frac{\Delta s}{\Delta t}
]

Angular velocity:

[
\omega=\frac{\Delta\theta}{\Delta t}
]

Position integration uses the midpoint heading:

[
\theta\_{\text{mid}}=\theta+\frac{\Delta\theta}{2}
]

[
\Delta x=\Delta s\cos(\theta\_{\text{mid}})
]

[
\Delta y=\Delta s\sin(\theta\_{\text{mid}})
]

### Assessment

The core odometry equations were correct.

No mathematical correction was necessary based on the available evidence.

A minor duplicate `theta` expression was found in the logging statement. This affects formatting, not odometry mathematics.

---

## 4. Controlled velocity experiment

### Hypothesis

If the robot is commanded to travel straight at 0.05 m/s, wheel-based odometry should report approximately 0.05 m/s under ideal rolling conditions.

### Parameters

| Parameter                  |                               Value |
| -------------------------- | ----------------------------------: |
| Commanded linear velocity  |                            0.05 m/s |
| Commanded angular velocity |                             0 rad/s |
| Command duration           | Approximately 4 seconds, wall-clock |
| Wheel radius               |                              0.10 m |
| Wheel separation           |                              0.60 m |

### Command

```bash
timeout 4s ros2 topic pub -r 10 /cmd_vel geometry_msgs/msg/Twist \
"{linear: {x: 0.05}, angular: {z: 0.0}}"

ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
"{linear: {x: 0.0}, angular: {z: 0.0}}"
```

### Observed odometry velocity

Selected readings:

```text
0.049999999999955594
0.05000000000013323
0.049999999999955594
0.05000000000013323
```

After stopping:

```text
1.3329337633680693e-10
1.0087486401731845e-10
2.993161274396398e-11
0.0
0.0
```

### Result

During movement:

[
v\_{\text{odom}}\approx0.050000\text{ m/s}
]

After stopping:

[
v\_{\text{odom}}\approx0
]

The tiny residual values were consistent with numerical precision effects.

**Conclusion:** The existing odometry node accurately recovered the commanded wheel-based velocity in this controlled simulation experiment.

This does not establish accuracy under wheel slip or other nonideal conditions.

---

## 5. Odometry versus Gazebo ground truth

The next objective was to compare the robot's estimated position with its physical position in Gazebo.

### Final odometry

```text
x = 0.2025 m
y = 0.0000 m
theta = 0.0000 rad
v = 0.0000 m/s
omega = 0.0000 rad/s
```

### Gazebo ground truth

Model:

```text
restaurant_robot
```

Measured position:

```text
x = 0.20255302600591851 m
y = -1.1701896041114591e-07 m
z = 0.049999992911387854 m
```

The Gazebo world position was read from the model's pose, not from an individual wheel or caster's local pose.

### Comparison

| Measurement                              | Position X |
| ---------------------------------------- | ---------: |
| Theoretical displacement for exactly 4 s | 0.200000 m |
| Odometry                                 | 0.202500 m |
| Gazebo ground truth                      | 0.202553 m |

Approximate difference between odometry and ground truth:

[
e=|0.202553026-0.2025|
]

[
\boxed{e\approx0.000053\text{ m}}
]ssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssssss

Equivalent to approximately:

[
\boxed{0.053\text{ mm}}
]

**Important limitation:** The odometry value was rounded to four decimal places, so this is not a high-precision error measurement.

The physical position was approximately 2.55 mm beyond the theoretical 0.200 m.

A possible explanation is that the actual simulation-time movement duration differed from the assumed four seconds.

The exact simulation-time interval was not measured, so this explanation remains unverified.

### Conclusion

Odometry and independent Gazebo ground truth agreed closely in this experiment.

There is no evidence from this test that the existing odometry mathematics needs changing.

---

## 6. Closed-loop distance control

The main engineering insight was that numerical velocity commands alone cannot guarantee arrival at a specific destination.

A controller needs:

1. Target distance.
2. Initial odometry position.
3. Updated odometry measurements.
4. Remaining-distance calculation.
5. Velocity commands.
6. Automatic stopping logic.

For forward movement along the positive X-axis:

[
d\_{\text{travelled}}=x\_{\text{current}}-x\_{\text{start}}
]

[
d\_{\text{remaining}}=d\_{\text{target}}-d\_{\text{travelled}}
]

Example:

Initial position:

[
x_0=0.20\text{ m}
]

Requested travel:

[
d=0.50\text{ m}
]

Target position:

[
x\_{\text{target}}=0.70\text{ m}
]

This was understood and calculated correctly.

For more general straight-line travel, both X and Y positions must be considered.

---

## 7. Review of adaptive braking mathematics

We continued the braking research started on Day 85.

The ideal stopping-distance model is:

[
d\_{\text{stop}}=\frac{v^2}{2a}
]

Where (a) is the positive braking deceleration magnitude.

For:

[
v=0.30\text{ m/s},\quad a=0.09\text{ m/s}^2
]

The gentle stopping distance is:

[
d\_{\text{stop}}=0.50\text{ m}
]

For:

[
v=0.20\text{ m/s},\quad a=0.09\text{ m/s}^2
]

[
d\_{\text{stop}}=0.2222\text{ m}
]

Adding a 0.10 m safety allowance:

[
d\_{\text{required}}=0.3222\text{ m}
]

We also considered reaction distance:

[
d\_{\text{reaction}}=vT
]

The controller should use updated `/odom` velocity measurements rather than relying only on the commanded velocity.

Wheel-based odometry nevertheless remains an estimate and may become unreliable during slipping.

---

## 8. Understanding jerk

Jerk describes how quickly acceleration changes.

[
j=\frac{\Delta a}{\Delta t}
]

Units:

[
\text{m/s}^3
]

Example:

Acceleration changes from 0 to −0.09 m/s² in 0.10 seconds:

[
j=-0.9\text{ m/s}^3
]

If the same change occurs over 0.30 seconds:

[
j=-0.3\text{ m/s}^3
]

The second transition has a lower jerk magnitude.

### Why it matters

Our robot may carry sensitive loads such as soup.

An abrupt change in acceleration can disturb the liquid.

However, limiting jerk does not automatically guarantee less spilling. Liquid oscillation depends on the full motion profile and container characteristics.

### Theoretical braking comparison

For initial velocity 0.30 m/s and maximum gentle deceleration 0.09 m/s²:

| Metric                                                                  | Constant braking | Jerk-limited braking |
| ----------------------------------------------------------------------- | ---------------: | -------------------: |
| Braking distance                                                        |          0.500 m |              0.545 m |
| Braking time                                                            |          3.333 s |              3.633 s |
| Required distance including 0.03 m reaction and 0.10 m safety allowance |          0.630 m |              0.675 m |

The jerk-limited case assumes a symmetric acceleration ramp with maximum jerk magnitude 0.30 m/s³.

These are theoretical predictions, not Gazebo measurements.

### Research conclusion

The preferred braking strategy should satisfy safety constraints first and then optimise smoothness.

---

## 9. Moving-human reasoning

We explored three scenarios:

- A stationary person blocking the robot's path.
- A person crossing the robot's trajectory.
- A person walking ahead in the same direction.

For movement along the same direction:

[
v\_{\text{relative}}=v\_{\text{robot}}-v\_{\text{person}}
]

If the robot is closing the gap:

[
TTC=\frac{d}{v\_{\text{relative}}}
]

Example:

[
v_r=0.30\text{ m/s}
]

[
v_p=0.20\text{ m/s}
]

[
d=0.50\text{ m}
]

Then:

[
v\_{\text{relative}}=0.10\text{ m/s}
]

[
TTC=5\text{ s}
]

I initially calculated 1.67 seconds by using robot speed instead of relative speed.

This mistake helped clarify the difference between absolute and relative motion.

### Research insight

A robot should not automatically assume all detected objects are stationary.

However, human behaviour is unpredictable.

Real-world navigation requires continuous feedback, uncertainty handling, and a conservative safety system.

**Status:** Theory only. Moving-person tracking and trajectory prediction have not been implemented.

---

## 10. Honest assessment of progress

### Demonstrated

- ROS2–Gazebo communication verified.
- Robot controlled using numerical Twist commands.
- Wheel-based odometry reviewed and tested.
- Commanded and measured velocities compared.
- Odometry position compared with independent Gazebo ground truth.
- Numerical braking problems solved.
- Relative velocity and time-to-collision concepts studied.
- Experimental assumptions and limitations identified.

### Not yet demonstrated

- Automatic travel to a specified distance.
- Closed-loop distance controller integrated into ROS2.
- Adaptive braking operating on the Gazebo robot.
- Jerk-limited braking in Gazebo.
- Physical load-stability measurements.
- Moving-person tracking and collision prediction.

### My weakness during this period

The learning process expanded into too many theoretical topics before completing practical integration.

Although the topics were relevant, the main implementation milestone remained unfinished.

**Correction:** Focus on completing one measurable engineering task before adding another advanced topic.

---

## 11. Next session — Practical implementation

### Priority 1: Closed-loop distance controller

Create:

```text
distance_controller.py
```

Inside the existing ROS2 package:

```text
projects/ros2-restaurant-delivery-robot/
ros2_ws/src/restaurant_robot_status/
restaurant_robot_status/
```

### First implementation task

Subscribe to `/odom`.

Record:

```text
start_x
current_x
distance_travelled
remaining_distance
```

Use:

[
d\_{\text{travelled}}=x\_{\text{current}}-x\_{\text{start}}
]

Initial target:

```text
0.50 m
```

At first, print the measurements without publishing movement commands.

Then add automatic forward movement and stopping in a separate controlled experiment.

### Design requirements

- Reuse the existing odometry node.
- Use numerical `/cmd_vel` commands.
- Do not run competing velocity publishers during controlled experiments.
- Detect stale or missing odometry feedback and command a safe stop.
- Record initial and final positions.
- Compare final odometry position against Gazebo ground truth.
- Measure stopping error.

### Success criterion

The robot travels toward a requested 0.50 m destination and stops automatically using odometry feedback.

The first experiment must report numerical stopping error. An acceptable error threshold should be chosen before testing, rather than selected afterward to make the result appear successful.

### After completing this milestone

1. Integrate the existing Day 85 adaptive braking logic.
2. Measure stopping performance.
3. Compare fixed versus adaptive braking.
4. Introduce jerk limiting.
5. Evaluate stopping-distance and smoothness trade-offs.

Do not begin pedestrian prediction or advanced navigation until these practical milestones are completed.

---

## 12. Restart instructions for the next study session

**Where I stopped:**

ROS2–Gazebo communication and odometry validation were completed.

The next unfinished task is implementing a closed-loop distance controller.

**Do not restart:**

- Odometry mathematics lessons.
- Wheel calibration experiments.
- ROS2 bridge fundamentals.
- Standalone braking mathematics from Day 85.

**Begin with:**

Understanding the `/odom` callback requirements for `distance_controller.py`, followed by my own implementation attempt.

### Final reflection

My most important learning was recognising the difference between commanding movement and controlling a destination.

A velocity command tells the robot how to move.

A closed-loop controller uses measurements to decide how its movement should change to achieve a goal.

For Mission World 2028, the priority now is transforming demonstrated mathematical understanding into functioning, measurable ROS2 robot behaviour.

**Next milestone: Travel 0.50 metres and stop automatically.**
