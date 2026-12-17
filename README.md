# BaseStation_MPC
Launch Zed 
```bash
ros2 launch zed_wrapper zed_camera.launch.py camera_model:=zed2i
```
Launch nav2
```bash
ros2 launch nav2_bringup navigation_launch.py   use_sim_time:=false   params_file:=/home/mt/Huskey_Nav2MPPI/nav2_params.yaml
```
Launch rviz2
```bash
ros2 launch nav2_bringup rviz_launch.py
```
```bash
rviz2 -d /home/mt/Huskey_Nav2MPPI/viewer.rviz
```
Clear costmap
```bash
ros2 service call /local_costmap/clear_entirely_local_costmap nav2_msgs/srv/ClearEntireCostmap {}
```
table height is 74cm \
rover height is 32, width 66, length 86, length without zed(back) 54
Run path publisher
```bash
ros2 run ros2 run husky_mpc path_publisher
```
local_costmap:
  local_costmap:
    ros__parameters:
      footprint: "[[0.0, 0.20], [0.0, -0.20], [-0.60, -0.20], [-0.60, 0.20]]"
      footprint_padding: 0.02
when table height 0.74, min_z: -0.56 max_z: 0.4
when table height 0.32, min_z =-0.98 max_z= -0.02 
```bash
ros2 topic echo /cmd_vel --csv > cmd_vel.csv
```
```bash
timeout 6 ros2 topic pub --rate 20 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 100.0}}"
```
```bash
timeout 6 ros2 topic pub --rate 20 /cmd_vel geometry_msgs/msg/Twist "{angular: {z: 100.0}}"
```
```bash
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"
```
```bash
ros2 bag record -o run_100 /zed/zed_node/odom /cmd_vel
```
```bash
timeout 6 ros2 topic pub --rate 20 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 100.0}}" ; ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist "{}"
```
