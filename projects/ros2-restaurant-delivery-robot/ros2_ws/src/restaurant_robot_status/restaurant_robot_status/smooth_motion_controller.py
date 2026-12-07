import rclpy 
import time 

from rclpy.node import Node 
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist  

class SmoothMotionController(Node): 

    def __init__(self): 

        self.command_speed = 0.0
        self.cruise_speed = 0.15  
        self.gentle_braking = 0.09 
        self.control_dt = 0.02

        self.gentle_acceleration = 0.09

        #self.brake_start_time = None 
        #self.brake_start_speed = None 

        super().__init__('smooth_motion_controller')

        self.target_distance = 1.00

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
        self.watchdog_timer = self.create_timer(
            0.10,
            self.watchdog_callback
        )
        self.control_timer = self.create_timer(
            self.control_dt,
            self.control_callback
        )

        self.finished = False
        self.braking_started = False
        self.current_x = None 
        self.current_velocity = 0.0
        #self.current_speed = 0.0  
 
        self.last_odom_time = None 

    def odom_callback(self, msg):

        self.last_odom_time = time.monotonic()

        self.current_x = msg.pose.pose.position.x
        self.current_velocity = abs(msg.twist.twist.linear.x)
  
        if self.start_x is None:
            self.start_x = self.current_x

    def control_callback(self):

        if self.current_x is None or self.finished:
            return

        if (self.last_odom_time is None or
            time.monotonic() - self.last_odom_time > 0.50):
            self.publisher.publish(Twist())
            return

        distance_travelled = self.current_x - self.start_x

        distance_remaining = (
            self.target_distance - distance_travelled
        )

        stopping_distance = (
            self.current_velocity ** 2
        ) / (2 * self.gentle_braking)

        cmd_vel = Twist()

        if distance_remaining <= 0:

            state = "TARGET_REACHED"
            self.command_speed = 0.0
            self.finished = True

        elif self.braking_started or distance_remaining <= stopping_distance:

            state = "BRAKING"

            if not self.braking_started: 

                self.get_logger().info(
                    '\ndistsnce =================BRAKING STARTED ========='
                    f'\nDistsnce travelled: {distance_travelled:.6f} m'
                    f'\nRemaining distance: {distance_remaining:.6f} m'
                    f'\nMeasured velocity: {self.current_velocity:.6f} m/s'
                    f'\nStopping distance: {stopping_distance:.6f} m'
                )

            self.braking_started = True


            self.command_speed = max(
                0.0,
                self.command_speed - self.gentle_braking * self.control_dt
            )
            if self.command_speed == 0.0:
                state = "ZERO_COMMAND_SENT"
                self.finished = True

        else: 

            if self.command_speed == 0.0: 

                self.get_logger().info(
                    'ACCELERATION STARTED'
                )
                
            if self.command_speed < self.cruise_speed: 
                state = "ACCELERATING"
                self.command_speed = min(
                   self.cruise_speed,
                   self.command_speed + self.gentle_acceleration * self.control_dt 
                )
            else:
                state = "CRUISING"

            
        cmd_vel.linear.x = self.command_speed
        cmd_vel.angular.z = 0.0

        self.publisher.publish(cmd_vel)

        self.get_logger().info(
            f'\nMeasured velocity: {self.current_velocity:.4f} m/s'
            f'\nCommanded velocity: {self.command_speed:.4f} m/s'
            f'\nStopping distance: {stopping_distance:.4f} m'
            f'\nRemaining distance: {distance_remaining:.4f} m'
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
                'Odometry timeout! Stopping robot.'
            )

        if self.finished: 
            self.publisher.publish(Twist())


def main(args=None):
    rclpy.init(args=args) 

    node = SmoothMotionController()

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

