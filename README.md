# ROS2 Workspace

## Лабораторная работа. Wild Thumper с Puma 560

В Gazebo появляется один робот. MAVProxy передаёт команды на колёса через ArduPilot SITL. ROS 2 передаёт нужные углы шести суставов Puma через `ros_gz_bridge`. Gazebo возвращает измеренные углы в `/joint_states`, а `robot_state_publisher` по ним вычисляет TF для RViz2.

### Видео демонстрации

[![Движение Wild Thumper и Puma 560 в Gazebo и RViz2](demo-preview.gif)](demo.mp4)

[Смотреть видео (MP4, 20 секунд)](demo.mp4)

В Gazebo платформа едет и поворачивает по командам MAVProxy, а ROS 2 в это же время поворачивает сустав `j2`. Справа в RViz2 видно фактическое движение руки.

### Настройка окружения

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

### Демонстрация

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