import rclpy 
import time 

from rclpy.node import Node 
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist  

class DistanceController(Node): 

    def __init__(self): 
        super().__init__('distance_controller')

        self.target_distance = 0.50 

        self.start_x = None 

        self.subscription = self.create_subscription( 
            Odometry, 
            '/odom',
            self.odom_callback, 
            10 
        ) 
        self.publisher = self.create_publisher(
            Twist,
            '/cmd_vel',
            10
        )
        self.finished = False 
        self.last_odom_time = None 
        self.watchdog_timer = self.create_timer( 
            0.10,
            self.watchdog_callback
        )

    def odom_callback(self, msg): 
        self.last_odom_time = time.monotonic() 

        if self.finished: 
            return 

        current_x  = msg.pose.pose.position.x 

        if self.start_x is None: 
            self.start_x = current_x 

        distance_travelled =  current_x - self.start_x 

        distance_reamining = self.target_distance - distance_travelled 

        cmd_vel = Twist()

        if distance_reamining <= 0: 
            state = "TARGET_REACHED"
            cmd_vel.linear.x = 0.0
            cmd_vel.angular.z = 0.0
            self.finished = True   
        else: 
            state = "CONTINUE"
            cmd_vel.linear.x = 0.05 

        cmd_vel.angular.z = 0.0 
        self.publisher.publish(cmd_vel)

        self.get_logger().info( 
            f'\nStart X: {self.start_x:.2f} m'
            f'\nCurrent X: {current_x:.2f} m'
            f'\nDistance travelled: {distance_travelled:.2f} m'
            f'\nDistance remaining: {distance_reamining:.2f} m'
            f'\nState: {state}'
        ) 

    def watchdog_callback(self): 

        if self.last_odom_time is None: 
            self.publisher.publish(Twist())
            return 

        elapsed_time = time.monotonic() - self.last_odom_time

        if not self.finished and elapsed_time > 0.50:

            self.finished = True 

            self.get_logger().error(
                'Odomentry timeout! Stopping robot.'
            )

        if self.finished: 
            self.publisher.publish(Twist())


def main(args=None): 
    rclpy.init(args=args) 

    node = DistanceController()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt: 
        pass
    finally:
        node.publisher.publish(Twist())

        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__': 
    main()

