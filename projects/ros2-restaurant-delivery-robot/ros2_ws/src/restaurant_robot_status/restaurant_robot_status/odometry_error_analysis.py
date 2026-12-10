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



