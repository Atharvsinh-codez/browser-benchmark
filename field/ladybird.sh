set -eu
gcc -O2 -shared -fPIC field/discard.c -o lab/discard.so
dir=lab/lady/squashfs-root/usr/libexec
if ! test -e "$dir/ladybird-render.bin"; then
    mv "$dir/ladybird-render" "$dir/ladybird-render.bin"
    printf '%s\n' '#!/bin/sh' 'export LD_PRELOAD="$(dirname "$0")/../../../../discard.so"' 'exec "$0.bin" "$@"' > "$dir/ladybird-render"
    chmod +x "$dir/ladybird-render"
fi
