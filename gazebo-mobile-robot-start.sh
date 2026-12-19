#!/bin/bash

set -e
cd -- "$(dirname -- "$0")"

if [ ! -f install/setup.bash ]; then
    echo 'Сначала соберите рабочую область командой colcon build.' >&2
    exit 1
fi

plugin_dir="$PWD/3rdparty/ardupilot_gazebo/build"
if [ ! -f "$plugin_dir/libArduPilotPlugin.so" ]; then
    echo 'Сначала соберите плагин ArduPilot по инструкции в README.md.' >&2
    exit 1
fi

source ./install/setup.bash
export GZ_SIM_SYSTEM_PLUGIN_PATH="$plugin_dir${GZ_SIM_SYSTEM_PLUGIN_PATH:+:$GZ_SIM_SYSTEM_PLUGIN_PATH}"
exec ros2 launch basic_robot mobile_manipulator.launch.py "$@"
