# Goodbye, 2026 — My first six months in robotics

*31 December 2026 · Mission World 2028*

This year I graduated in computer science and began studying robotics. Looking back through my learning logs, I can see how much my questions changed in six months. In June, I wanted to know how to make a robot move. By December, I was trying to understand how well it could stop.

## A question from the kitchen

My experience working in restaurants gave me a problem I wanted to investigate. Imagine carrying a bowl of soup when someone steps into your path. Your feet stop, but the soup keeps moving.

**How early should a delivery robot begin braking to protect the person in front of it and minimise the risk of spilling its load?**

That question gave me a reason to study sensor timing, velocity and braking distance together. I began building a restaurant delivery robot in ROS 2 and Gazebo, where I could change one condition at a time and observe the result.

## Moments worth remembering

In September, I ran `ros2 node list` and saw `/odometry_node` in the terminal. It was a small milestone. I had a working node, and a new question followed almost immediately. How could I check whether the robot’s estimate of its movement was accurate?

In October, I explored the geometry of a two-link robotic leg. I calculated where the foot would land from the joint angles, then worked backwards from a target position. Using the resulting angles to recover the original target gave me a way to check my own calculations.

In November, I compared braking strategies. A gentler stop required more room. A delayed response used up some of that room before braking even began. I started recording the assumptions behind each test so I could explain why two runs produced different results.

December brought my favourite debugging lesson of the year. Gazebo showed nearly a metre of travel, while my analysis reported zero displacement from odometry. I checked the raw readings and found that my loop kept reusing the starting position. After I corrected it and aligned all 564 measurements by time, the two displacement estimates differed by **0.46 mm at the final timestamp**.

That figure describes the endpoint of one simulated run. The part I’m proudest of is that I could trace the discrepancy back to a specific line of reasoning, fix the code and explain why the result changed.

## What I’m taking into 2027

I ended the year working through C++ functions, revisiting mechanics and measuring a 1.5 V cell with a multimeter. Those exercises exposed gaps in my understanding and helped me decide where to start next year.

In 2027, I want to compare fixed and adaptive braking under the same conditions, publish the data and make the experiments easy to reproduce. I also want to connect what I learn about electronics to the decisions my software makes. Whether a real bowl of soup stays level is still an open question.

Six months ago, I couldn’t have described the experiment I want to run next. Now I can. That’s the change I’ll remember most about 2026.

Goodbye, 2026. I’ll close this year’s log with the same words I used at the end of so many study sessions.

**Let’s continue tomorrow.**

*Pradip Mainali*
