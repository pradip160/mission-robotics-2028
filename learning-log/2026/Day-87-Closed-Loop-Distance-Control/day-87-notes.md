# Day 87 — Closed-Loop Distance Control: First Autonomous 0.50 m Run

**Mission:** Mission World 2028 — Embodied Robotics  
**Project:** ROS 2 Jazzy + Gazebo restaurant delivery robot  
**Work recorded:** 1–2 December 2026  
**Previous log:** Day 86 — ROS2–Gazebo Validation and Closed-Loop Control Research  
**Status:** First odometry-feedback distance-control run demonstrated; one independent Gazebo ground-truth displacement comparison completed. Adaptive braking is **not yet integrated**.

## 1. Objective

Replace manual command-and-`sleep` stopping with a ROS 2 controller that:

1. Records the robot's position when a new travel task begins.
2. Reads live wheel-based odometry from `/odom`.
3. Estimates distance travelled and distance remaining.
4. Publishes forward velocity to `/cmd_vel` until 0.50 m has been travelled.
5. Commands zero velocity and latches a finished state at the target.

The goal is a measurable **closed-loop distance controller**, not yet a smooth/adaptive braking controller.

## 2. Existing components reused

- Gazebo restaurant robot with a differential-drive plugin.
- ROS 2 → Gazebo `/cmd_vel` bridge (`geometry_msgs/msg/Twist` → `gz.msgs.Twist`).
- Gazebo → ROS 2 wheel-joint state bridge.
- Previously developed `odometry_node.py`, which computes `/odom` from wheel joint positions.
- Independent Gazebo model pose from `/world/restaurant_world/dynamic_pose/info` for ground-truth comparison.

The original odometry mathematics and Gazebo wheel model were **not rebuilt or recalibrated** for this task.

## 3. New controller: `distance_controller.py`

Local source path:

```text
projects/ros2-restaurant-delivery-robot/ros2_ws/src/
restaurant_robot_status/restaurant_robot_status/distance_controller.py
```

The implementation developed during the session included:

- `Odometry` subscriber on `/odom`.
- `Twist` publisher on `/cmd_vel`.
- `target_distance = 0.50` m.
- `start_x` initialised once from the first received odometry measurement.
- `distance_travelled = current_x - start_x`.
- `distance_remaining = target_distance - distance_travelled`.
- `CONTINUE` decision: publish `linear.x = 0.05` m/s, `angular.z = 0`.
- `TARGET_REACHED` decision: publish zero velocities and latch `finished = True`.
- A timer-based odometry watchdog designed to command STOP after 0.50 s without feedback and to keep STOP commands active after completion.

The implementation assumes motion along the **positive odometry X-axis**. This is a deliberately limited first experiment, not a general 2D path-length controller.

### Debugging corrections

- Corrected earlier Python/ROS2 syntax and spelling issues.
- Added the missing `self.publisher.publish(cmd_vel)` call; constructing a `Twist` message alone does not move the robot.
- Ensured `finished` is not reset to `False` on subsequent callbacks after a target has been reached.
- Corrected the watchdog's `Twist()` call and missing `if` colon.
- Added a best-effort STOP publish on ordinary shutdown.
- `python3 -m py_compile .../distance_controller.py` **passed**.

**Important distinction:** Passing compilation does not prove runtime safety. The watchdog's reaction to intentionally lost odometry, startup feedback loss, controller crash, and transport-message loss has **not** been experimentally verified yet. A ROS 2 software watchdog is not a substitute for an independent actuator-level command timeout on real hardware.

## 4. Stage 1 — Verify measurement while manually moving

At rest, the new controller correctly reported:

```text
Start X: 0.00 m
Current X: 0.00 m
Distance travelled: 0.00 m
Distance remaining: 0.50 m
```

The robot was then moved manually using a forward velocity command followed by a zero-velocity command. Keeping both odometry and distance-controller processes alive across trials yielded:

| Measurement | Start | Manual trial 1 | Manual trial 2 |
|---|---:|---:|---:|
| Initial controller X | 0.00 m | 0.00 m | 0.00 m |
| Odometry X | 0.0000 m | 0.1493 m | 0.2985 m |
| Distance travelled (displayed) | 0.00 m | 0.15 m | 0.30 m |
| Distance remaining (displayed) | 0.50 m | 0.35 m | 0.20 m |
| Controller state | CONTINUE | CONTINUE | CONTINUE |

Exact remaining distance after the second manual trial, from the reported odometry value:

\[
0.50 - 0.2985 = 0.2015\ \text{m}
\]

**Evidence:** The distance controller retained the starting position and updated relative distance correctly as the robot moved.

### Debugging lesson: reference frames and restarts

Restarting the **odometry node** resets its local pose estimate, but does **not** reset the Gazebo robot's world position. Restarting the **distance controller** makes its next received `/odom` pose the start of a new task. Restarting one component mid-experiment without resetting the others can invalidate comparisons. During a controlled run, keep both processes running and record initial conditions.

## 5. Stage 2 — First autonomous distance-control run

With Gazebo, the existing odometry pipeline and the `/cmd_vel` bridge operating, the distance controller was started as the velocity-command source. No manual `sleep` command was used to determine stopping time.

### Observed controller output near target

```text
Start X: 0.00 m
Current X: 0.50 m
Distance travelled: 0.50 m
Distance remaining: 0.00 m
State: CONTINUE

Start X: 0.00 m
Current X: 0.50 m
Distance travelled: 0.50 m
Distance remaining: -0.00 m
State: TARGET_REACHED
```

The odometry node subsequently reported:

```text
Pose X: 0.5001 m
```

**Interpretation:** The controller reached its target condition and commanded STOP; odometry showed a final X near 0.50 m. A rounded log line showing `0.00` remaining in `CONTINUE` is not contradictory: the state uses the unrounded floating-point value. The log output stopped after `finished` was latched because the odometry callback returns early; under the implemented watchdog logic, zero-velocity commands may still continue to be published by the timer.

The first run's absolute Gazebo world X did **not** match the odometry origin because their coordinate origins differed. No physical error was calculated by subtracting those two absolute positions.

## 6. Stage 3 — Independent Gazebo ground-truth displacement

We then performed a subsequent 0.50 m movement with a recorded **starting Gazebo world position**, keeping the robot in its current world location.

**Initial Gazebo model X:**

```text
2.2662278751985054 m
```

**Final Gazebo model X:**

```text
2.7664309056208034 m
```

Ground-truth displacement:

\[
\Delta x_{GT} = 2.7664309056208034 - 2.2662278751985054
\]

\[
\boxed{\Delta x_{GT} = 0.500203030422298\ \text{m}}
\]

Signed distance error relative to the 0.500000 m requested displacement:

\[
e = 0.500203030422298 - 0.500000 = +0.000203030422298\ \text{m}
\]

\[
\boxed{e \approx +0.203\ \text{mm} \quad (0.0406\%\ \text{of target})}
\]

| Metric | Result |
|---|---:|
| Requested displacement | 0.500000 m |
| Gazebo ground-truth displacement | 0.500203 m |
| Signed overshoot | +0.000203 m |
| Percentage overshoot | +0.0406% |
| Earlier provisional baseline tolerance | ±0.020 m |
| Within provisional tolerance? | Yes |

**Conditions/limitations:** This displacement calculation assumes that the robot did not move between recording the starting Gazebo pose and beginning the subsequent run, or after stopping before measuring the final pose. Gazebo world position is independent of wheel-integrated odometry in this comparison. The second run's full `/odom` trace and precise command/stop timestamps were not recorded here, so this is not a fully synchronised time-series comparison. The result reflects the current idealised simulation configuration; it is not hardware safety evidence.

## 7. Demonstrated versus unverified

### Demonstrated in this session

- A new ROS 2 node subscribed to `/odom` and tracked displacement relative to its first odometry measurement.
- Relative position was consistent across consecutive manual motion tests when nodes remained running.
- The controller published numerical `/cmd_vel` commands and selected `TARGET_REACHED` at the requested displacement.
- The simulated robot stopped after the target condition.
- A subsequent run yielded a 0.500203 m displacement from independent Gazebo model poses.

### Still unverified or incomplete

- Watchdog fault injection: deliberately stop `/odom` mid-run and confirm timely STOP/latching.
- Startup feedback timeout and protection against controller-process failure.
- Full logging of command timestamps, odometry timestamps, final pose, and repeated-run variation.
- Gradual/adaptive braking integrated with this ROS 2 controller.
- Jerk-limited braking, variable friction, sensor delay, soup sloshing, and real hardware performance.
- General target following for arbitrary heading, curved path or 2D path distance.

## 8. Key lessons

1. A velocity command is not a distance command; stopping at a goal requires state feedback.
2. Always separate odometry-relative displacement from absolute Gazebo world coordinates.
3. A consistent starting reference is essential: do not restart just one node during a controlled experiment.
4. Compare **displacements**, not unrelated absolute coordinates.
5. Threshold decisions should use full-precision values even if the log prints only two decimal places.
6. Separate functional success from safety claims; a compiling watchdog still needs fault-injection tests.
7. Preserve a working baseline so new braking methods can be compared fairly.

## 9. Next practical tasks — continue Day 87, then Day 88

**Before changing the baseline controller:**

1. Save a working copy of `distance_controller.py` locally and eventually commit it as the **fixed-speed baseline**; the GitHub learning log alone does not include the controller source.
2. Verify the feedback-loss watchdog by deliberately interrupting odometry during a controlled low-speed Gazebo run, with the simulation pause/emergency-stop method ready. Observe command cessation or repeated zero velocity; record latency and latch behaviour. Also verify startup no-odom behaviour. **Do not treat this as real-world safety certification.**
3. Repeat the 0.50 m baseline with clearly recorded starting/final Gazebo positions and run duration, so we have a reproducible comparison reference.

**Then move to the next implementation milestone:** Integrate the existing Day 85 adaptive-braking mathematics into a separate controller variant and compare **stopping distance error, completion time, achieved acceleration and the smoothness of velocity changes**, using the same target and initial conditions. Do not introduce pedestrian prediction or new navigation features before this integration is tested.

**Resume point:** Day 87 is functionally successful. Next, validate the watchdog and preserve the baseline before extending adaptive braking.
