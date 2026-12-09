import rclpy
import csv

from rclpy.node import Node 
from nav_msgs.msg import Odometry

class OdometryPhaseLogger(Node):
    def __init__(self):
        super().__init__('odometry_phase_logger')

        self.csv_file = open("odometry.csv", "w", newline="")
        self.writer = csv.writer(self.csv_file)
        self.writer.writerow(["time", "x", "y", "velocity"])

        self.received_first_msg = False 

        self.subscription = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

    def odom_callback(self, msg): 

        current_time = (
            msg.header.stamp.sec 
            + msg.header.stamp.nanosec * 1e-9
        )

        x = msg.pose.pose.position.x 
        y = msg.pose.pose.position.y 
        velocity = msg.twist.twist.linear.x 

        self.writer.writerow([
            current_time, 
            x, 
            y, 
            velocity
        ])

        if not self.received_first_msg:

            self.get_logger().info(
                "First odometry message received"
            )
            self.received_first_msg = True 


def main(args=None):
    rclpy.init(args=args)

    node = OdometryPhaseLogger()

    try: 
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.csv_file.close()

        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
