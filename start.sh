
#!/usr/bin/bash
trap 'kill 0' EXIT 
#EXIT
source /Users/rob/projects/venv39/bin/activate
pushd /Users/rob/projects/platypy
YAML_INPUT=${1:-/Users/rob/projects/dat/tiktokthing3.yaml}
INDRIVER=$2
DEFAULT="IAC_DRIVER b1"
DRIVER=${INDRIVER:-DEFAULT}
echo "Driver $DRIVER"
sleep 1

 python src/MamlReader.py --input $YAML_INPUT --use-driver "$DRIVER" &
popd
wait