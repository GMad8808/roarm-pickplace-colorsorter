import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction, SetEnvironmentVariable
from launch_ros.actions import Node


def generate_launch_description():

    pkg_roarm = get_package_share_directory('roarm')
    pkg_pickplace = get_package_share_directory('roarm_pickplace')

    urdf_file = os.path.join(pkg_pickplace, 'urdf', 'roarm_gazebo.urdf')
    world_file = os.path.join(pkg_pickplace, 'worlds', 'pickplace.world')

    with open(urdf_file, 'r') as f:
        robot_description = f.read()

    # Point Gazebo to the parent of the roarm package so it can resolve
    # package://roarm/meshes/ URIs correctly
    gazebo_model_path = SetEnvironmentVariable(
        name='GAZEBO_MODEL_PATH',
        value=os.path.join(pkg_roarm, '..', '..')  # points to share/
    )

    # Launch Gazebo with our world
    gazebo = ExecuteProcess(
        cmd=[
            'gazebo', '--verbose', world_file,
            '-s', 'libgazebo_ros_init.so',
            '-s', 'libgazebo_ros_factory.so',
        ],
        output='screen'
    )

    # Publish robot description
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}],
        output='screen'
    )

    # Spawn the robot arm into Gazebo — delayed 15s to let Gazebo fully start
    spawn_robot = TimerAction(
        period=15.0,
        actions=[
            Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                arguments=[
                    '-entity', 'roarm',
                    '-topic', 'robot_description',
                    '-x', '0.0',
                    '-y', '0.0',
                    '-z', '0.75'
                ],
                output='screen'
            )
        ]
    )

    # RViz
    rviz_config = os.path.join(pkg_roarm, 'rviz', 'rviz_basic_settings.rviz')
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        output='screen'
    )

    return LaunchDescription([
        gazebo_model_path,
        gazebo,
        robot_state_publisher,
        spawn_robot,
        rviz,
    ])