#/nav_msgs/Path
#pose contains geometry_msgs/PoseStamped
#each pose has: x,y,orientation (quaternion)
import math
import rclpy
from rclpy.parameter import Parameter
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.signals import SignalHandlerOptions

def bezier_point(t, p0, p1, p2, p3):
    x = (
        (1 - t)**3 * p0[0]
        + 3 * (1 - t)**2 * t * p1[0]
        + 3 * (1 - t) * t**2 * p2[0]
        + t**3 * p3[0]
    )
    y = (
        (1 - t)**3 * p0[1]
        + 3 * (1 - t)**2 * t * p1[1]
        + 3 * (1 - t) * t**2 * p2[1]
        + t**3 * p3[1]
    )
    return x, y


def bezier_yaw(t, p0, p1, p2, p3):
    dx = (
        3 * (1 - t)**2 * (p1[0] - p0[0])
        + 6 * (1 - t) * t * (p2[0] - p1[0])
        + 3 * t**2 * (p3[0] - p2[0])
    )
    dy = (
        3 * (1 - t)**2 * (p1[1] - p0[1])
        + 6 * (1 - t) * t * (p2[1] - p1[1])
        + 3 * t**2 * (p3[1] - p2[1])
    )
    return math.atan2(dy, dx)


def create_path(navigator):

    path = Path()

    path.header.frame_id = "odom"
    path.header.stamp = navigator.get_clock().now().to_msg()

    start = (0.0, 0.0)
    goal = (10.0, 5.0)
    
    p0 = (start[0], start[1])
    p1 = (start[0] + 3.0, start[1])
    p2 = (goal[0] - 3.0, goal[1])
    p3 = (goal[0], goal[1] )

    number_of_points = 300
    for i in range(number_of_points + 1):
        t = i / number_of_points
        x, y = bezier_point(t, p0, p1, p2, p3)
        yaw = bezier_yaw(t, p0, p1, p2, p3)
        pose = PoseStamped()

        pose.header.frame_id = "odom"
        pose.header.stamp = navigator.get_clock().now().to_msg()

        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = 0.0

        # Convert yaw to quaternion
        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 0.0
        pose.pose.orientation.z = math.sin(yaw / 2.0)
        pose.pose.orientation.w = math.cos(yaw / 2.0)

        path.poses.append(pose)

    return path

def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    navigator = BasicNavigator()

    path_pub = navigator.create_publisher(Path,"generated_path",
        QoSProfile(
            depth=1,
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL))

    print("Waiting for Nav2 to become active...")

    navigator.waitUntilNav2Active(navigator='controller_server',
                              localizer='controller_server')

    print("Generating curved path...")

    path = create_path(navigator)
    path_pub.publish(path)

    print("generated path published")
    print("Path generated.")
    print("Sending path to MPPI...")

    navigator.followPath(
        path,
        controller_id="FollowPath"
    )
    try:
        while not navigator.isTaskComplete():
            feedback = navigator.getFeedback()
            if feedback is not None:
                print("Distance to goal:",round(feedback.distance_to_goal, 2),"meters")
    except KeyboardInterrupt:
        navigator.cancelTask()    

    result = navigator.getResult()

    if result == TaskResult.SUCCEEDED:
        print("Path completed successfully!")
    elif result == TaskResult.CANCELED:
        print("Navigation canceled.")
    else:
        print("Navigation failed.")
    rclpy.shutdown()


if __name__ == "__main__":
    main()