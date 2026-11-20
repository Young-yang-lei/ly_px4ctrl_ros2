#!/usr/bin/env python3
"""Set PX4 MAVLink message intervals used by MAVROS IMU/odometry topics."""

import argparse
import sys

import rclpy
from mavros_msgs.srv import MessageInterval, ParamSet


def set_rate(node, client, message_id, rate):
    request = MessageInterval.Request()
    request.message_id = message_id
    request.message_rate = float(rate)
    future = client.call_async(request)
    rclpy.spin_until_future_complete(node, future, timeout_sec=3.0)
    if not future.done():
        node.get_logger().error(
            f"Timed out setting MAVLink message {message_id} to {rate:g} Hz")
        return False
    response = future.result()
    success = bool(response and response.success)
    if success:
        node.get_logger().info(
            f"MAVLink message {message_id} requested at {rate:g} Hz")
    else:
        node.get_logger().error(
            f"FCU rejected the rate request for MAVLink message {message_id}")
    return success


def set_real_parameter(node, client, parameter_id, value):
    """Set a PX4 float parameter through MAVROS, if that service is available."""
    request = ParamSet.Request()
    request.param_id = parameter_id
    request.value.integer = 0
    request.value.real = float(value)
    future = client.call_async(request)
    rclpy.spin_until_future_complete(node, future, timeout_sec=3.0)
    if not future.done():
        node.get_logger().warning(
            f"Timed out setting PX4 parameter {parameter_id}; "
            "ODOMETRY rate may remain limited")
        return False
    response = future.result()
    if response and response.success:
        node.get_logger().info(
            f"PX4 parameter {parameter_id} requested as {value:g}")
        return True
    node.get_logger().warning(
        f"PX4 rejected or does not provide parameter {parameter_id}; "
        "ODOMETRY rate may remain limited")
    return False


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            'Configure MAVROS rates. IMU rates affect /mavros/imu/data. '
            'ODOMETRY affects /mavros/odometry/in, not /out.'))
    parser.add_argument('--imu-rate', type=float, default=200.0)
    parser.add_argument('--attitude-rate', type=float, default=200.0)
    parser.add_argument(
        '--odometry-rate', type=float, default=200.0,
        help='Set MAVLink ODOMETRY rate (default: 200 Hz). Use 0 to skip it.')
    parser.add_argument(
        '--service', default='/mavros/set_message_interval',
        help='MAVROS MessageInterval service name.')
    args, ros_args = parser.parse_known_args(argv)

    rclpy.init(args=ros_args)
    node = rclpy.create_node('set_mavros_message_rates')
    client = node.create_client(MessageInterval, args.service)
    if not client.wait_for_service(timeout_sec=10.0):
        node.get_logger().error(f'MAVROS service unavailable: {args.service}')
        node.destroy_node()
        rclpy.shutdown()
        return 1

    # MAVLink IDs: ATTITUDE=30, ATTITUDE_QUATERNION=31,
    # HIGHRES_IMU=105, ODOMETRY=331.
    requests = [
        (30, args.attitude_rate),
        (31, args.attitude_rate),
        (105, args.imu_rate),
    ]
    if args.odometry_rate > 0.0:
        requests.append((331, args.odometry_rate))

        # PX4 may apply a separate low-pass/output limit to MAVLink ODOMETRY.
        # This parameter is not present on every PX4 version, so failure is
        # reported as a warning while the message interval request continues.
        parameter_client = node.create_client(ParamSet, '/mavros/param/set')
        if parameter_client.wait_for_service(timeout_sec=3.0):
            set_real_parameter(
                node, parameter_client, 'MAV_ODOM_LP', args.odometry_rate)
        else:
            node.get_logger().warning(
                'MAVROS parameter service unavailable; skipped MAV_ODOM_LP')

    ok = True
    for message_id, rate in requests:
        # Continue after an unsupported message ID so the remaining streams
        # can still be configured on firmware variants with different support.
        ok = set_rate(node, client, message_id, rate) and ok
    node.destroy_node()
    rclpy.shutdown()
    # A missing MAV_ODOM_LP is non-fatal because older PX4 versions do not
    # expose it; the message interval result remains the primary status.
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
