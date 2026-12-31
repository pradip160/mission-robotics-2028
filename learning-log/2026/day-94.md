# Day 94 — What changes and what stays the same?

**17–31 December 2026 · One catch-up entry after Day 93**  
Restaurant delivery robot · C++, mathematics, physics and electronics

On Day 93 I tested whether my braking code could accidentally send a robot backwards. I finished the year wondering why I had put 100 in every row of a table.

## The mistake I want to remember

I was tracing four withdrawals. I treated each row as a different customer. In the actual exercise, one customer kept using the same account. I also wrote the remaining balance in the column for the function’s return value. The function returned a Boolean.

Here is my corrected trace, assuming an unsuccessful withdrawal leaves the balance unchanged.

| Call | Before | Requested | Returned | After |
|---|---:|---:|---|---:|
| 1 | 100 | 30 | true | 70 |
| 2 | 70 | 50 | true | 20 |
| 3 | 20 | 40 | false | 20 |
| 4 | 20 | 10 | true | 10 |

The amount is passed by value. The function gets a copy. The balance is passed by reference, so changing it changes the caller’s balance. The next call starts with what the previous call left behind.

My robot has the same problem if I reset its speed at every time step. Before I write a loop, I want to answer two questions. **What must survive this step? What does the function tell me about this step?**

## Other things I worked through

- **C++ input.** I practised checking a battery percentage against 0–100 and asking whether the robot carries food and whether a charger is available. I got stuck when the next prompt seemed to be skipped. With ordinary numeric `std::cin >> bool`, use 0 for false and 1 for true. Entering 2 can set the stream’s failure flag. If I want a 1/2 menu, I need to read an integer, validate it and convert it explicitly. I still need to test recovery after bad input.
- **Motion.** I revised signs, distance, displacement and the instant velocity reaches zero. A robot moving at 0.30 m/s during a 0.10 s delay travels 0.03 m before braking begins. I can check that part. I still want to derive the braking distance myself and explain when a model should clamp velocity to zero.
- **Decisions.** I sketched the order in which a robot could check its own state, read sensors and decide whether to move. A clear side alone cannot tell me whether turning that way will take food to the right table.

## My first measurements

| Probe arrangement on a 1.5 V cell | Recorded reading |
|---|---:|
| Red on positive, black on negative | +1.556 V |
| Probes reversed | −1.558 V |
| Both on the same terminal | About 0 V |

I used to describe voltage as the rate of current flow. The meter helped me separate the ideas. It compares the potential at the red probe with the potential at the black probe. I changed the order of the comparison. The cell stayed the same.

A volt is one joule per coulomb. An ampere is one coulomb per second. A cell can still show a voltage with the external circuit open. I also practised reasoning about how length, thickness, material and temperature affect resistance. My next step is to compare a prediction with a measurement.

## Where I stopped

This was a foundations entry. I have no new Gazebo run or physical spill test to report here. I decided I want to study hardware and software together. I still want to build the same restaurant robot.

**Next session · 20 minutes** — Cover the readings above. Draw the three probe positions and predict each sign. Explain the zero in one sentence. Keep my first answer even if I have to correct it.

