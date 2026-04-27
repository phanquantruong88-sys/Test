#!/system/bin/sh
killall -9 sys_update 2>/dev/null
killall -9 frida-server 2>/dev/null
rm -f /data/local/tmp/sys_update*
cp /sdcard/hook /data/local/tmp/sys_update
chmod 777 /data/local/tmp/sys_update
nohup /data/local/tmp/sys_update -D >/dev/null 2>&1 &
