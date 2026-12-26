set -eu
npm ci
node_modules/.bin/playwright-core install --with-deps firefox webkit ffmpeg
fetch(){
    curl -fLsS "$1" -o "$2"
    printf '%s  %s\n' "$3" "$2" | sha256sum -c -
}
fetch https://github.com/brave/brave-browser/releases/download/v1.101.68/brave-browser_1.101.68_amd64.deb /tmp/brave.deb b42cd44a50005c4bae9779ce6376051336722da3de0672fb5260d9c472a0cb25
dpkg-deb -x /tmp/brave.deb /tmp/brave
fetch https://github.com/h4ckf0r0day/obscura/releases/download/v0.2.9/obscura-x86_64-linux.tar.gz /tmp/ob.tar.gz c96b3997f6a9993b113d3f680d4c0799583dace51bc6329803b34d9ec9c71b25
mkdir -p /tmp/ob
tar xf /tmp/ob.tar.gz -C /tmp/ob
fetch https://github.com/servo/servo/releases/download/v0.9.0/servo-x86_64-linux-gnu.tar.gz /tmp/servo.tar.gz c4426acafa27794883e852bda70a68abf04e26dbe1ffe8d8099571bba3bac9ab
tar xf /tmp/servo.tar.gz -C /tmp
fetch https://github.com/plasmate-labs/plasmate/releases/download/v0.5.1/plasmate-x86_64-linux /tmp/plasmate 4ba2feca669ffec5a895f4fd0fbb505be4d02ac355d9f4e69a3e8716237c61a8
chmod +x /tmp/plasmate
