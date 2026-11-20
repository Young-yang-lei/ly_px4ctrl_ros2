# px4ctrl ROS 2 Humble

This package is the ROS 2 Humble port of the controller in `px4ctrl_ros`.

Required ROS 2 packages:

- `rclcpp`
- `mavros` and `mavros_msgs`
- `quadrotor_msgs` with `PositionCommand`, `TakeoffLand`, and `Px4ctrlDebug`

The ROS 2 `PositionCommand` message used here has the fields `pos`, `vel`, and
`acc`. A ROS 1 `quadrotor_msgs` package cannot be used directly.

Build from the workspace root after sourcing Humble, MAVROS, and the ROS 2
`quadrotor_msgs` workspace:

```bash
colcon build --symlink-install --packages-select px4ctrl
source install/setup.bash
ros2 launch px4ctrl run_ctrl_launch.py
```

The controller subscribes to:

- `/mavros/state`
- `/mavros/extended_state`
- `odom` (defaults to `/Odometry`, FAST-LIO output; override with `odom_topic:=...`)
- `cmd` (remapped by the launch file)
- `/mavros/imu/data`
- `/mavros/rc/in`
- `/mavros/battery`
- `takeoff_land`

It publishes attitude commands to `/mavros/setpoint_raw/attitude`, trajectory
start triggers to `/traj_start_trigger`, and debug messages to `/debugPx4ctrl`.

MAVROS message rates are configured on the FCU through `MAV_CMD_SET_MESSAGE_INTERVAL`.
After MAVROS is running, request 200 Hz IMU-related messages with:

```bash
ros2 run px4ctrl set_mavros_message_rates.py
```

This configures `ATTITUDE`, `ATTITUDE_QUATERNION`, and `HIGHRES_IMU`, which feed
`/mavros/imu/data`. Use `--odometry-rate 200` only for FCU-generated
`/mavros/odometry/in`. `/mavros/odometry/out` is a ROS-to-FCU subscriber; its
rate is limited by the upstream odometry publisher (for example FAST-LIO's
laser scan rate), so MAVROS cannot increase it to 200 Hz.
