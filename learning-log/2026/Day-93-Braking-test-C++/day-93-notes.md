# Day 93 — C++ Braking Controller and Test Discrepancies

**Date:** December 16, 2026  
**Environment:** Ubuntu 24.04, C++, g++  
**Project:** Restaurant Delivery Robot  
**File:** cpp_learning/braking_controller.cpp

## What I implemented

I implemented a simple braking controller in C++. It is still an
early-stage implementation, and I need to improve its logic and
reliability before integrating it into ROS 2.

I first learned basic C++ concepts with the help of AI and then
attempted to implement some of the mathematical concepts I had
previously practised in Python.

I created a basic program that asks the user to enter:

- Current velocity
- Acceleration
- Time step

The program calculates the predicted velocity and determines
whether the robot should stop to prevent an unintended direction
reversal.

I also implemented direction detection and motion classification.

### Direction

- FORWARD
- BACKWARD
- STATIONARY

### Motion behaviour

- SPEEDING UP
- SLOWING DOWN
- CONSTANT SPEED
- STOPPED

## Mathematical concepts practised

I practised basic kinematics to calculate predicted velocity,
detect direction reversal and determine the updated velocity.

### Predicted velocity

v_predicted = v_current + a × Δt

### Zero-crossing detection

product = v_current × v_predicted

When the product is negative, the current and predicted velocities
have opposite directions.

When the product is zero, at least one of the velocities is zero.

During braking, the controller sets the updated velocity to zero
when the product is less than or equal to zero.

### Speed calculation

initial_speed = abs(current_velocity)

updated_speed = abs(updated_velocity)

I learned that speed is the magnitude of velocity. I used absolute
values to compare the initial and updated speeds independently
of the direction of movement.

## C++ concepts practised

- Variables and data types
- Mathematical operators
- Conditional statements
- if, else if and else
- User input using std::cin
- Terminal output using std::cout
- Absolute values using std::abs
- Assignment and comparison operators
- Compilation and debugging

## Experimental validation

I performed eight experiments using different combinations of
velocity and acceleration.

The time step was 1 second for every experiment.

### Experimental parameters

| Test | Current velocity (m/s) | Acceleration (m/s²) |
|------|------------------------|---------------------|
| A | 0.50 | -0.10 |
| B | -0.50 | 0.10 |
| C | -0.50 | -0.10 |
| D | 0.50 | 0.10 |
| E | -0.50 | 0.00 |
| F | 0.05 | -0.10 |
| G | -0.05 | 0.10 |
| H | 0.00 | 0.00 |

### Originally recorded results

| Test | Predicted velocity | Updated velocity | Direction | Behaviour |
|------|--------------------|------------------|-----------|-----------|
| A | 0.40 | 0.40 | Forward | Slowing down |
| B | -0.40 | -0.40 | Backward | Slowing down |
| C | -0.40 | -0.40 | Backward | Slowing down |
| D | 0.40 | 0.40 | Forward | Slowing down |
| E | -0.50 | -0.50 | Stationary | Stopped |
| F | -0.05 | 0.00 | Forward | Slowing down |
| G | 0.05 | 0.00 | Backward | Slowing down |
| H | 0.00 | 0.00 | Stationary | Stopped |

### Mathematically expected results after review

| Test | Predicted velocity | Updated velocity | Direction | Behaviour |
|------|--------------------|------------------|-----------|-----------|
| A | 0.40 | 0.40 | Forward | Slowing down |
| B | -0.40 | -0.40 | Backward | Slowing down |
| C | -0.60 | -0.60 | Backward | Speeding up |
| D | 0.60 | 0.60 | Forward | Speeding up |
| E | -0.50 | -0.50 | Backward | Constant speed |
| F | -0.05 | 0.00 | Stationary | Stopped |
| G | 0.05 | 0.00 | Stationary | Stopped |
| H | 0.00 | 0.00 | Stationary | Stopped |

All velocities are expressed in m/s.

Only three of my eight recorded results fully matched the
expected results.

I still need to repeat the experiments to identify whether the
remaining discrepancies were caused by incorrect inputs, program
logic or mistakes while recording the results.

## Mistakes I made

### 1. Assignment and comparison operators

During implementation, I confused the assignment operator (=)
with the equality comparison operator (==).

I investigated the problem after observing unexpected behaviour
in multiple experiments.

I learned that an incorrect assignment inside a conditional
statement can change the value of a variable and produce
unintended behaviour.

### 2. Confusing direction with speed

I struggled to classify motion when the robot was travelling
backwards.

I initially confused negative velocity with decreasing speed.

I learned that a robot can travel backwards while either
speeding up, slowing down or maintaining constant speed.

### 3. Confusing constant velocity with stationary motion

During Experiment E, the current and updated velocities were
both -0.50 m/s.

I assumed that because both values were equal, the robot
should be stationary.

This assumption was incorrect.

The robot was travelling backwards at a constant speed.
A stationary robot must have zero velocity.

### 4. Incorrect direction detection

My original implementation compared the updated velocity with
zero to determine the direction.

During debugging, I changed this condition because I believed
my experimental prediction was correct.

I later realised that my original comparison against zero
was correct.

The direction should be determined using the sign of the
updated velocity.

### 5. Incorrect physical units

I incorrectly displayed the unit of the velocity product.

Since both velocities are measured in m/s, their product has
the unit m²/s².

I need to pay more attention to dimensional analysis when
implementing mathematical equations.

## What I learned from debugging

One of my biggest mistakes today was assuming that my prediction
was always correct.

Whenever the program produced a different result, I sometimes
immediately changed the implementation without independently
verifying my mathematical prediction.

As a result, I introduced additional logical errors while trying
to correct existing ones.

I learned that an unexpected result can come from several sources:

- Incorrect mathematical predictions
- Incorrect experimental inputs
- Incorrect program logic
- Incorrect interpretation of results
- Mistakes while recording experimental data

In future experiments, I will calculate the expected results
before running the program, inspect intermediate variables and
change one condition at a time.

I will also repeat previous experiments after modifying the code
to check whether I have introduced new problems.

## Unresolved problems

- Direction detection needs to be corrected and verified.
- Stopped and constant-speed classification need further testing.
- Experiments C and D produced unexpected recorded velocities.
- The product unit needs to be corrected.
- The program does not handle invalid numerical input.
- The controller accepts acceleration that can increase speed.
- The implementation currently performs only one simulation step.
- The controller has not yet been integrated into ROS 2 or Gazebo.

## Next session

1. Revise velocity, speed, acceleration and dimensional analysis.
2. Review the current implementation.
3. Correct direction detection and motion classification.
4. Repeat all eight experiments.
5. Compare experimental results with mathematical predictions.
6. Learn input validation and while loops.
7. Handle invalid user input without restarting the program.

## Personal reflection

Today, I spent a considerable amount of time debugging a relatively
small C++ program.

I was confident about some of my predictions, but after reviewing
the results, I realised that several of my assumptions were wrong.

I also discovered that I sometimes understand what a program
should do but struggle to translate that understanding into
correct mathematical conditions and implementation.

This is one of the weaknesses I want to overcome.

I used AI to learn concepts, review my reasoning and identify
mistakes. I attempted the implementation and debugging myself.

My priority is to develop the ability to understand a problem,
derive the mathematics, implement a solution, investigate errors
and explain my results independently.

I want to become capable of building systems that I genuinely
understand, even if the process takes longer.
