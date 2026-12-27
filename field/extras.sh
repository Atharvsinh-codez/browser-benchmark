set -eu
mkdir -p lab/kitefull
root=$(realpath lab/kitefull)
image=ghcr.io/cloudflare/kitesurf@sha256:1eb607fb2cf06866323eb72e911829c3ca9c682eebea15d3460013e7d5d0ee67
id=$(docker create --platform linux/amd64 "$image")
trap 'docker rm "$id" >/dev/null' EXIT
docker cp "$id:/opt/kitesurf/." "$root"
docker cp "$id:/usr/local/bin/workerd" "$root/workerd"
chmod u+w "$root/entrypoint.sh" "$root/config.capnp"
python3 - "$root" <<'PY'
from pathlib import Path
import sys
root=Path(sys.argv[1])
for name in ('entrypoint.sh','config.capnp'):
    p=root/name
    p.write_text(p.read_text().replace('/opt/kitesurf',str(root)).replace('/usr/local/bin/workerd',str(root/'workerd')))
PY
fetch_commit(){
    git init -q "$1"
    git -C "$1" fetch -q --depth=1 "$2" "$3"
    git -C "$1" checkout -q --detach FETCH_HEAD
}
fetch_commit lab/ego https://github.com/citrolabs/ego-lite.git 98d33c9de9d3a3d5dcfe1fe9cea64c8cf0feb29f
fetch_commit lab/bridge https://github.com/opencue/agenticbrowser.git 3c55b851b8e167a1d7c107a8b16e54ac5c85d19f
cp -r lab/bridge/package/ego-linux lab/ego/package/
(cd lab/ego/package/ego-browser && CI=true npm ci --ignore-scripts --no-audit && npm run build)
