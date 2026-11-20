  px4ctrl 的 imu 输入固定为 /mavros/imu/data；里程计输入默认是 FAST-LIO 发布的 /Odometry。
  run_ctrl_launch.py 支持通过 odom_topic:=... 覆盖该输入，不应把控制器默认接到
  /mavros/odometry/out。

  启动这个launch文件之前，先启动mavros；然后执行
  ros2 run px4ctrl set_mavros_message_rates.py
  把 ATTITUDE、ATTITUDE_QUATERNION、HIGHRES_IMU 请求到 200 Hz。
  如果需要检查飞控回传的 MAVLink ODOMETRY，可额外执行
  ros2 run px4ctrl set_mavros_message_rates.py --odometry-rate 200
  但它只影响 /mavros/odometry/in，不会改变 /mavros/odometry/out。
  在启动mavros的时候要注意namespace，应该是ros2 launch mavros px4.launch  'namespace:=/'
  可以检查mavros发布的话题名称，比如说确保是/mavros/state，而不是/mavros/mavros/state
  然后依次启动fastlio, livox驱动
  ros2 topic hz /mavros/imu/data
  ros2 topic hz /Odometry
  检查真实输入频率。/mavros/odometry/out 是 ROS 发往飞控的输入端，
  /mavros/odometry/in 才是 MAVLink ODOMETRY 从飞控回传后的发布端。

  /Odometry 发布数据以后 ros2 launch px4ctrl run_ctrl_launch.py
  同时ros2 param get /mavros/setpoint_raw thrust_scaling
  如果Double value is: nan
  ros2 param set /mavros/setpoint_raw thrust_scaling 1.0
  再次检查 thrust_scaling 参数直至为1.0

  在一个终端中ros2 launch px4ctrl run_ctrl_launch.py来
  打开另一个终端输入ros2 topic pub --once /takeoff_land quadrotor_msgs/msg/TakeoffLand "{takeoff_land_cmd: 1}"以起飞
  输入ros2 topic pub --once /takeoff_land quadrotor_msgs/msg/TakeoffLand "{takeoff_land_cmd: 2}"以降落
