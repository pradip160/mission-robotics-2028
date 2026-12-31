# Day 94 — C++ Robot Battery Decisions and Electronics Fundamentals

**Date:** 31 December 2026  
**Study sessions:** 17–31 December 2026  
**Project:** Mission World 2028 — Restaurant Delivery Robot  
**Environment:** Ubuntu 24.04, C++, terminal, digital multimeter and 1.5 V cell  
**Previous entry:** Day 93 — C++ Braking Controller and Test Discrepancies

## Why I worked on this

On Day 93 I tested what happens when a braking calculation takes velocity through zero. This time I worked on another decision the robot will have to make. Does it have enough energy to continue a delivery?

My C++ program starts with a battery percentage entered by a person. My meter gives me a reading in volts. I realised I could write the decision first and still have no idea how a real robot would get that percentage.

## 1. C++ — What I implemented

I wrote a terminal program that asks for the battery percentage, whether the robot is carrying food and whether a charger is available. I used a while loop to repeat the battery question for numbers outside 0–100 and an if/else chain to classify valid readings.

### Boundary checks

These are the expected results from my conditions. I still need to record a full terminal test run.

| Battery input (%) | Expected result |
| --- | --- |
| −1 | Ask again |
| 0 and 10 | CRITICAL — stop safely and contact the operator |
| 11 and 25 | LOW BATTERY |
| 26 | Leave the low-battery branch |
| 100 | Accept the upper limit |
| 101 | Ask again |

I also had NORMAL and HIGH branches. I still need to test their boundary and decide how food and charger status affect the action. A valid answer of “no charger available” should reach the decision logic. Asking the question repeatedly until the answer becomes yes would hide a real problem.

### Debugging the missing third question

When I entered words such as `yes` or `true`, the program seemed to skip the next question. I was reading directly into a `bool`. In the default numeric mode, a failed extraction sets the stream’s failure flag. The following read cannot proceed normally while that flag remains set.

| Input method | Meaning |
| --- | --- |
| Default `std::cin >> bool` | 0 means false, 1 means true |
| `std::boolalpha` | Accepts true and false |
| My proposed 1/2 menu | Read an integer, validate it, then convert the choice to a Boolean |

**Correction to my earlier notes.** Entering 2 directly into a Boolean can set the failure flag. It does not mean false. For invalid text, I need to clear the failed state and discard the bad input before trying again. The range check alone cannot do this.

## 2. C++ — Functions, references and state

I practised tracing a function that takes a balance by reference and an amount by value. It returns a Boolean indicating whether the withdrawal succeeded.

My original answer started every row at 100 because I assumed there were four customers. I also put the remaining money in the return column. Here is the corrected hand calculation for one account.

| Call | Balance before | Amount | Return value | Balance after |
| --- | ---: | ---: | --- | ---: |
| 1 | 100 | 30 | true | 70 |
| 2 | 70 | 50 | true | 20 |
| 3 | 20 | 40 | false | 20 |
| 4 | 20 | 10 | true | 10 |

The third call helped me understand the difference. It returns false, and there is still 20 in the account. The fourth call can use that 20. In my braking controller, each time step must likewise start with the velocity left by the previous step.

## 3. Electronics — Charge, current and voltage

I started by asking what is already inside a copper wire before I connect a battery. Copper already contains mobile electrons. Random motion can continue even when equal amounts of charge cross a point in opposite directions and the net current is zero. In a metal, electron drift is opposite to conventional current.

| Quantity | Relationship | Unit |
| --- | --- | --- |
| Net charge transferred | Q = I × t for constant current | coulomb (C) |
| Average current | I = Q / t | ampere (A), or C/s |
| Potential difference | V = energy transferred / charge | volt (V), or J/C |

### Worked exercise — Two motors

If 10 C passes through each motor, a 6 V supply transfers 6 × 10 = 60 J and a 12 V supply transfers 12 × 10 = 120 J. The charge is the same in both examples. Without the elapsed time I cannot calculate the average current. These were calculations on paper.

### Practical experiment — Measuring a 1.5 V cell

**Question:** What changes when I move the probes while keeping the same cell?

| Red probe | Black probe | Recorded DC voltage |
| --- | --- | ---: |
| Positive terminal | Negative terminal | +1.556 V |
| Negative terminal | Positive terminal | −1.558 V |
| Same terminal as black | Same terminal as red | Approximately 0 V |

The meter displays the potential at red minus the potential at black. Reversing the probes reversed the sign. The magnitudes differed by 0.002 V. I did not establish a cause for that small difference. On the same terminal, both probes were at nearly the same potential.

**Mistake I made:** I described voltage as the rate of current flow. The cell can have a potential difference across its terminals even when the external circuit is open. Current tells me how much net charge passes a point per second.

### Resistance — Predictions to test

I compared wires on paper, changing one property at a time.

- A longer copper wire has higher resistance at the same cross-section and temperature.
- A thicker copper wire has lower resistance at the same length and temperature. At a fixed voltage across the wire, more current can flow.
- Warming ordinary copper increases its resistance. Rubber has far fewer mobile charge carriers than copper.
- A motor can draw much more current than a sensor. That made me want to understand voltage drop and heating in the connecting wires.

I have not measured those wire comparisons yet.

## 4. Mathematics and the robot

I revised signed numbers, distance, displacement and the difference between speed and velocity. At 0.30 m/s, a 0.10 s delay adds 0.030 m of travel before braking starts. I still need to derive the braking part independently.

The same habit helps with the battery program. I need to write the unit beside each number. **1.556 V is a measured potential difference. My program expects a percentage.** Estimating charge would require information about the battery chemistry and operating conditions. Dividing the reading by 1.5 would give me an unreliable answer.

## 5. What I learned and what remains open

I wrote the input and classification logic, traced the function calls on paper and recorded three meter readings. I have yet to integrate the hardware with the program or test a complete charging policy in Gazebo.

## Next session

1. Draw the three probe arrangements from memory. Predict the sign and explain the zero before checking my results.
2. Test the C++ input with 0, 1, 2 and a word. Record whether the next question still accepts input after each attempt.
3. Trace the same four withdrawals with the third amount changed to 20. Explain the final call without running code.
4. Write a decision table for a robot at 15% battery with and without food and a charger. Mark any case where I need more information before deciding.

## Personal reflection

I used to feel embarrassed that I could launch a robot in simulation and still struggle to explain a battery. Now I have a specific question to carry into January. If I remove the keyboard from my program, where will the first number come from?
