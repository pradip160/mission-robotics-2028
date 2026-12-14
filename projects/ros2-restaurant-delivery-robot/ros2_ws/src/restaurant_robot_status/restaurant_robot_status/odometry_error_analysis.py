import csv 


def interpolate_position(t1, t2, x1, x2, target_time):

    total_time_interval = t2 - t1 

    elapsed_time = target_time - t1 

    fraction = elapsed_time / total_time_interval 

    total_displacement = x2 - x1 

    delta_x_estimated = fraction * total_displacement  

    estimated_position = x1 + delta_x_estimated

    return estimated_position



t1 = 200.00 
t2 = 200.04 

x1 = 0.100 
x2 = 0.108 

target_time = 200.03 

result = interpolate_position(
    t1,
    t2,
    x1,
    x2,
    target_time
)
print("Interpolated position:", result) 


def find_surrounding_measurements(odometry, target_time): 

    for i in range(1, len(odometry)): 

        previous = odometry[i - 1]
        current = odometry[i]

        t1 = previous["time"]
        t2 = current["time"]

        if t1 <= target_time <= t2:
            x1 = previous["x"]
            x2 = current["x"]
            return t1, t2, x1, x2
        
    return None
        
test_odometry = [
    {"time": 100.000, "x": 0.100},
    {"time": 100.001, "x": 0.101},
    {"time": 100.002, "x": 0.102},
    {"time": 100.003, "x": 0.103},
    {"time": 100.004, "x": 0.104}
]

target_time = 100.0027 

result = find_surrounding_measurements(test_odometry, target_time) 


if result is not None: 

    t1, t2, x1, x2 = result

    estimated_x = interpolate_position(
        t1, t2, x1, x2, target_time
    ) 

    print("Selected timestamps:", t1, t2) 
    print("Interpolated position:", estimated_x) 

else:
    print("No matching timestamps found") 

ground_truth = []
with open("ground_truth_adaptive_test1.csv", "r") as file: 
    reader = csv.DictReader(file)
    for row in reader: 
        time = float(row["time"])
        x =  float(row["x"])
        y = float(row["y"])
        ground_truth.append({"time": time, "x": x , "y": y})

odometry = [] 
with open("odometry_adaptive_test1.csv", "r") as file: 
    reader = csv.DictReader(file)
    for row in reader: 
        time = float(row["time"])
        x = float(row["x"])
        y = float(row["y"]) 
        velocity = float(row["velocity"])
        odometry.append({"time": time, "x": x, "y": y, "velocity": velocity})


overlap_start = max(ground_truth[0]["time"], odometry[0]["time"])
overlap_end = min(ground_truth[-1]["time"], odometry[-1]["time"])


motion_threshold = 0.01 

first_motion_time = None 
last_motion_time = None 

moving_samples = 0 

for row in odometry: 

    velocity = row["velocity"]
    time = row["time"]

    if abs(velocity) > motion_threshold:
        moving_samples += 1 

        if first_motion_time is None: 
            first_motion_time = time 
 
        last_motion_time = time 


window_start = first_motion_time - 1.0 
window_end = last_motion_time + 1.0

ground_truth_window = []
odometry_window = []

for row in ground_truth: 

    time = row["time"] 

    if window_start <= time <= window_end: 
        ground_truth_window.append(row)

for row in odometry: 

    time = row["time"]

    if window_start <= time <= window_end: 
        odometry_window.append(row)

gt = ground_truth_window[0]

target_time = gt["time"]
gt_x = gt["x"]

result = find_surrounding_measurements(
    odometry_window,
    target_time
)

if result is not None: 
    t1, t2, x1, x2 = result
    estimated_odo_x = interpolate_position(t1, t2, x1, x2, target_time)

    print("Gazebo timestamp: ", target_time) 
    print("Gazebo x position: ", gt_x)
    print("Interpolated odomentry X position: ", estimated_odo_x)
    print("Selected odomentry timestamps: ", t1, t2) 

else: 
    print("Measurement cannot be aligned") 

initial_odom_x = estimated_odo_x 
initial_gt_x = gt_x 

error_results = []
for gt in ground_truth_window: 

    target_time = gt["time"]

    result = find_surrounding_measurements(
        odometry_window,
        target_time
    )

    if result is None: 
        continue 

    t1, t2, x1, x2 = result 
    interpolated_odo_pose = interpolate_position(t1, t2, x1, x2, target_time)
    odometry_displacement = interpolated_odo_pose - initial_odom_x
    gazebo_displacement = gt ["x"] - initial_gt_x
    error_mm = (odometry_displacement - gazebo_displacement) * 1000

    error_results.append({
        "time": target_time,
        "odometry_displacement": odometry_displacement, 
        "gazebo_displacement": gazebo_displacement, 
        "error_mm": error_mm
    })
    
print("Total aligned measurements: ", len(error_results))

if error_results: 
    print("First result: ", error_results[0])
    print("Last result: ", error_results[-1])

print("\n--- ODOMETRY DIAGNOSTIC ---")

print("First odometry record:", odometry_window[0])

print("Middle odometry record:", odometry_window[len(odometry_window) // 2])

print("Last odometry record:", odometry_window[-1])

print(
    "Minimum odometry X:",
    min(row["x"] for row in odometry_window)
)

print(
    "Maximum odometry X:",
    max(row["x"] for row in odometry_window)
)

last_gt = ground_truth_window[-1]
target_time = last_gt["time"]

result = find_surrounding_measurements(
    odometry_window,
    target_time
)


if target_time == ground_truth_window[-1]["time"]:

    print("\n--- MAIN LOOP DEBUG ---")

    print("Initial odometry X:", initial_odom_x)
    print("Current interpolated odometry X:", interpolated_odo_pose)
    print("Calculated odometry displacement:", odometry_displacement)



print ("\n --- FINAL TIMESTAMP ALIGMENT ---")
print("Gazebp final timestamp: ", target_time) 
print("Gazebo_final_x: ", last_gt["x"])
print("Surrounding odometry measurements: ", result) 

if result is not None: 

    t1, t2, x1, x2 = result 

    final_odom_x = interpolate_position(t1, t2, x1, x2, target_time)

    print("Interolated final odometry X:", final_odom_x)



print("\n --- MOTION WINDOW ---")

print("Ground truth samples:", len(ground_truth_window))
print("Odometry samples:", len(odometry_window))

if ground_truth_window and odometry_window: 
    print("First ground truth:", ground_truth_window[0])
    print("Last ground truth:", ground_truth_window[-1])

print("Moving samples: ",  moving_samples)
print("First motion timestamp: ", first_motion_time)
print("Last motion timestamp: ", last_motion_time)


print("\n--- ERROR DEVELOPMENT OVER TIME ---")

for i in range(0, len(error_results), 30):

    measurement = error_results[i]

    relative_time = measurement["time"] - first_motion_time

    print(
        "Time:", round(relative_time, 3),
        "Error (mm):", round(measurement["error_mm"], 6)
    )

print("Final error (mm):", error_results[-1]["error_mm"])


print("\n --- STARTUP ERROR ANALYSIS ---") 

for measurement in error_results: 

    relative_time = measurement["time"] - first_motion_time 

    if 0.0 <= relative_time <= 0.6:

        print(
            "Time:", round(relative_time, 4),
            "Error (mm):", round(measurement["error_mm"], 6)
        )


print("\n--- EARLY STARTUP INVESTIGATION ---")

for measurement in error_results:

    relative_time = measurement["time"] - first_motion_time

    if -0.20 <= relative_time <= 0.15:

        print(
            "Time:", round(relative_time, 4),
            "Odom (mm):", round(measurement["odometry_displacement"] * 1000, 6),
            "Gazebo (mm):", round(measurement["gazebo_displacement"] * 1000, 6),
            "Error (mm):", round(measurement["error_mm"], 6)
        )

time_shifts = [-0.010, -0.005, 0.0, 0.005, 0.010] 


for shift in time_shifts: 
    print(f"\n--- Compare startup errors (shift: {shift}s) ---")    

    startup_errors = []
    for measurement in error_results:
        relative_time = measurement["time"]  - first_motion_time 

        if not (0 <= relative_time <= 0.15):
            continue 
        shifted_target_time = measurement["time"] + shift
   
        result = find_surrounding_measurements(
            odometry_window,
            shifted_target_time
        )
        if result is None: 
            continue
        t1, t2, x1, x2 = result

        if t2 <= t1: 
            continue
        
        shifted_odom_x = interpolate_position(
            t1, t2, x1, x2, shifted_target_time
        )

        odometry_displacement = shifted_odom_x - initial_odom_x
        gazebo_displacement = measurement["gazebo_displacement"]
        error_mm = (
            odometry_displacement - gazebo_displacement
        ) * 1000

        startup_errors.append(error_mm)

    print("Startup measurements:", len(startup_errors))



    if startup_errors:
        max_error = max(abs(error) for error in startup_errors)

        print("Maximum absolute startup error:", round(max_error, 6), "mm")

    else:
        print("No startup measurements were processed")

print("\n--- REAL EXPIREMENT DATA ---")

print("Ground truth samples:", len(ground_truth))
print("Odometry samples:", len(odometry))

print("Ground truth first timestamp:", ground_truth[0]["time"])
print("Ground truth last timestamp:", ground_truth[-1]["time"])

print("Odometry first timestamp:", odometry[0] ["time"])
print("Odometry last timestamp:", odometry[-1] ["time"])

print("Overlap start:", overlap_start)
print("Overlap end:", overlap_end)



