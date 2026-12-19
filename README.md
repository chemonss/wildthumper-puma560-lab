# ROS2 Workspace

## Лабораторная работа. Wild Thumper с Puma 560

В Gazebo появляется один робот. MAVProxy передаёт команды на колёса через ArduPilot SITL. ROS 2 передаёт нужные углы шести суставов Puma через `ros_gz_bridge`. Gazebo возвращает измеренные углы в `/joint_states`, а `robot_state_publisher` по ним вычисляет TF для RViz2.

### Подготовка один раз

Открой терминал Ubuntu 22.04. Нужен [ROS 2 Humble Desktop](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html) с `ros-dev-tools`. Затем из корня этого репозитория скачай закреплённые версии ArduPilot и его плагина.

```bash
git submodule update --init --recursive
```

Добавь [репозиторий Gazebo](https://gazebosim.org/docs/harmonic/install_ubuntu/) и установи Harmonic вместе с мостом именно для этой версии Gazebo.

```bash
sudo apt update
sudo apt install -y curl
sudo curl -fsSL https://packages.osrfoundation.org/gazebo.gpg -o /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg
echo 'deb [signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] https://packages.osrfoundation.org/gazebo/ubuntu-stable jammy main' | sudo tee /etc/apt/sources.list.d/gazebo-stable.list
sudo apt update
sudo apt install -y gz-harmonic ros-humble-ros-gzharmonic-bridge ros-humble-ros-gzharmonic-sim \
  ros-humble-sdformat-urdf ros-humble-example-interfaces libgz-sim8-dev libopencv-dev rapidjson-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev
```

Подготовь зависимости SITL и MAVProxy штатным скриптом ArduPilot. Он сам вызовет `sudo` там, где это нужно. Затем собери пакет ROS и плагин.

```bash
SKIP_AP_GRAPHIC_ENV=1 3rdparty/ardupilot/Tools/environment_install/install-prereqs-ubuntu.sh -y
source ~/.profile
source /opt/ros/humble/setup.bash
colcon build
GZ_VERSION=harmonic cmake -S 3rdparty/ardupilot_gazebo -B 3rdparty/ardupilot_gazebo/build
cmake --build 3rdparty/ardupilot_gazebo/build --target ArduPilotPlugin -j 4
```

### Показ работы

Все три терминала открывай в корне этого репозитория.

1. **Терминал 1. Gazebo и RViz2.** Запусти `./gazebo-mobile-robot-start.sh` и дождись появления робота.
2. **Терминал 2. MAVProxy.** Запусти `./sitl-start.sh`. При первом запуске собирается ArduPilot Rover. Дождись `ArduPilot Ready`, затем дай датчикам ещё примерно полминуты на калибровку. Введи первые две команды по одной строке. Если появится `Accels inconsistent` или `Gyros inconsistent`, подожди немного и повтори `arm throttle`. Последнюю команду вводи после сообщения `Throttle armed`.

   ```text
   mode manual
   arm throttle
   rc 3 1600
   ```

   `1500` — нейтраль, `1600` — небольшой газ. Для поворота во время движения ненадолго введи `rc 1 1570`, затем верни `rc 1 1500`.

3. **Терминал 3. Манипулятор.** Пока платформа едет, задай угол `0.6` радиана суставу `j2`.

   ```bash
   source install/setup.bash
   ros2 topic pub --once /arm/j2/position std_msgs/msg/Float64 '{data: 0.6}'
   ```

   В Gazebo плечо повернётся вместе с движущейся базой. В RViz2 видно это же движение сустава и его ось TF. Команда ниже покажет массивы `name` и `position`, где напротив `j2` должно быть значение около `0.6`.

   ```bash
   ros2 topic echo --once /joint_states
   ```

4. **Остановка.** В MAVProxy введи `rc 3 1500`, `rc 1 1500` и `disarm`. Чтобы вернуть сустав в исходное положение, отправь `'{data: 0.0}'` в тот же топик. Закрой запущенные команды через Ctrl+C.

### Что объяснить на защите

- Gazebo считает физику робота. ArduPilot SITL — контроллер колёс, запущенный в виде программы. MAVProxy — консоль, из которой ты даёшь ему команды.
- `puma_560_mobile.sdf` описывает семь звеньев и шесть вращательных суставов Puma. Неподвижный сустав `puma_mount` соединяет верхнюю площадку Wild Thumper с основанием Puma. Это один объект в симуляции.
- Puma уменьшена до 35% исходных размеров. Массы и моменты инерции пересчитаны соответственно масштабу, чтобы лёгкая колёсная база могла нести манипулятор. Монтаж находится в центре площадки.
- `mobile_manipulator.launch.py` соединяет описания моделей, запускает Gazebo, мост ROS 2, `robot_state_publisher` и RViz2. Для колёс остаются исходный `ArduPilotPlugin` и настройки `wildthumper.parm`. Для руки есть шесть топиков `/arm/j1/position` … `/arm/j6/position`, по одному числу в радианах на сустав.
- Топик — именованный канал сообщений. `/arm/j2/position` содержит команду, а `/joint_states` содержит измеренное положение. TF — дерево координатных систем, которое показывает, где одно звено находится относительно другого. RViz2 читает эти данные, чтобы нарисовать текущее положение руки.

## Исходные учебные примеры

Collection of packages from ROS2 For Beginners course.

## ROS2 Setup

Compatible with Ubuntu 22.04 and ROS2 Humble Hawksbill. 

### Add Repository

    sudo apt install software-properties-common
    sudo add-apt-repository universe
    sudo apt update && sudo apt install curl -y
    sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
    sudo apt update
    sudo apt upgrade

 
### Install ROS2 Humble Hawksbill

    sudo apt install ros-humble-desktop ros-dev-tools

### Add to ~/.bashrc

    # ROS
    source /opt/ros/humble/setup.bash
    source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash

## Build

### Build all workspace packages or only one of them

    colcon build

    colcon build --packages-select my_robot_interfaces
    colcon build --packages-select my_robot_bringup
    colcon build --packages-select my_cpp_pkg
    colcon build --packages-select my_py_pkg --symlink-install
    colcon build --packages-select basic_robot --symlink-install

#### Build ArduPilot-Gazebo from sources

    (cd ./3rdparty/ardupilot_gazebo && mkdir -p build && cd build && cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_POLICY_VERSION_MINIMUM=3.5 && make -j4)

### Add executable to path

    source ./install/local_setup.bash

### Run packages individually

    ros2 run my_cpp_pkg cpp_node
    ros2 run my_cpp_pkg robot_news_station
    ros2 run my_cpp_pkg smartphone
    ros2 run my_cpp_pkg number_publisher
    ros2 run my_cpp_pkg number_counter
    ros2 run my_cpp_pkg add_two_ints_server
    ros2 run my_cpp_pkg add_two_ints_client_no_oop
    ros2 run my_cpp_pkg add_two_ints_client
    ros2 run my_cpp_pkg number_counter_reset_caller
    ros2 run my_cpp_pkg hw_status_publisher
    ros2 run my_cpp_pkg battery
    ros2 run my_cpp_pkg led_panel

    ros2 run my_py_pkg py_node
    ros2 run my_py_pkg robot_news_station
    ros2 run my_py_pkg smartphone
    ros2 run my_py_pkg number_publisher
    ros2 run my_py_pkg number_counter
    ros2 run my_py_pkg add_two_ints_server
    ros2 run my_py_pkg add_two_ints_client_no_oop
    ros2 run my_py_pkg add_two_ints_client
    ros2 run my_py_pkg number_counter_reset_caller
    ros2 run my_py_pkg hw_status_publisher
    ros2 run my_py_pkg battery
    ros2 run my_py_pkg led_panel

### Launch

    ros2 launch my_robot_bringup robot_news_station.launch.py
    ros2 launch my_robot_bringup number_app.launch.py

# Debug

    gz topic -e -t /world/default/pose/info -n 1 | grep -A 12 'name: "Puma560"'

    gz service -s /world/empty/set_pose \
    --reqtype gz.msgs.Pose --reptype gz.msgs.Boolean --timeout 1000 \
    --req 'name: "Puma560", position: {x: 1.0, y: 0.5, z: 0.0}'
