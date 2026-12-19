#!/bin/bash

set -e
cd -- "$(dirname -- "$0")"

if [ ! -f 3rdparty/ardupilot/Tools/autotest/sim_vehicle.py ]; then
    echo 'Сначала выполните git submodule update --init --recursive.' >&2
    exit 1
fi

mkdir -p ./sitl
cd ./sitl
exec python3 ../3rdparty/ardupilot/Tools/autotest/sim_vehicle.py \
    -v Rover --model JSON --add-param-file=../wildthumper.parm "$@"
