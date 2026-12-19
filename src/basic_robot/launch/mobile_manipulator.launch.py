import os
from pathlib import Path
import xml.etree.ElementTree as ET

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, SetEnvironmentVariable
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def build_robot(models):
    # Keep the original rover, including its wheel joints and ArduPilot plugin.
    robot = ET.parse(models / 'wildthumper' / 'model.sdf').getroot()
    rover = robot.find('model')
    arm = ET.parse(models / 'puma_560_mobile.sdf').find('model')
    rover.extend(arm)

    topics = []
    for joint in arm.findall("joint[@type='revolute']"):
        name = joint.get('name')
        topic = f'/arm/{name}/position'
        topics.append(topic)
        controller = ET.SubElement(
            rover, 'plugin', filename='gz-sim-joint-position-controller-system',
            name='gz::sim::systems::JointPositionController',
        )
        ET.SubElement(controller, 'joint_name').text = name
        ET.SubElement(controller, 'topic').text = topic
        ET.SubElement(controller, 'use_velocity_commands').text = 'true'
        ET.SubElement(controller, 'cmd_max').text = '0.6'

    simulation_sdf = ET.tostring(robot, encoding='unicode')

    # The ROS SDFormat parser shares the geometry but only needs the TF tree and visuals.
    for plugin in rover.findall('plugin'):
        rover.remove(plugin)
    for link in rover.findall('link'):
        for sensor in link.findall('sensor'):
            link.remove(sensor)
        for material in link.findall('visual/material'):
            pbr = material.find('pbr')
            if pbr is not None:
                material.remove(pbr)
    for mesh in rover.findall('link/visual/geometry/mesh/uri'):
        mesh.text = mesh.text.replace('model://wildthumper/', 'model://basic_robot/models/wildthumper/')
        mesh.text = mesh.text.replace('model://basic_robot/', 'package://basic_robot/')

    return simulation_sdf, ET.tostring(robot, encoding='unicode'), topics


def generate_launch_description():
    share = Path(get_package_share_directory('basic_robot'))
    models = share / 'models'
    world = share / 'worlds' / 'mobile_manipulator.sdf'
    simulation_sdf, description, arm_topics = build_robot(models)
    resource_path = os.pathsep.join(filter(None, [
        str(models), str(share.parent), os.getenv('GZ_SIM_RESOURCE_PATH'),
    ]))
    gui = LaunchConfiguration('gui')
    rviz = LaunchConfiguration('rviz')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('rviz', default_value='true'),
        SetEnvironmentVariable('GZ_SIM_RESOURCE_PATH', resource_path),
        ExecuteProcess(
            cmd=['gz', 'sim', '-r', str(world)], output='screen', condition=IfCondition(gui),
        ),
        ExecuteProcess(
            cmd=['gz', 'sim', '-s', '-r', str(world)], output='screen', condition=UnlessCondition(gui),
        ),
        Node(
            package='ros_gz_sim', executable='create', output='screen',
            arguments=['-world', 'lab', '-name', 'wildthumper', '-z', '0.10',
                       '-string', simulation_sdf],
        ),
        Node(
            package='ros_gz_bridge', executable='parameter_bridge', output='screen',
            arguments=[
                '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
                '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
                *[f'{topic}@std_msgs/msg/Float64]gz.msgs.Double' for topic in arm_topics],
            ],
        ),
        Node(
            package='robot_state_publisher', executable='robot_state_publisher',
            parameters=[{
                'robot_description': ParameterValue(description, value_type=str),
                'use_sim_time': True,
            }],
        ),
        Node(
            package='rviz2', executable='rviz2', condition=IfCondition(rviz),
            arguments=['-d', str(share / 'rviz' / 'mobile_manipulator.rviz')],
            parameters=[{'use_sim_time': True}],
        ),
    ])
