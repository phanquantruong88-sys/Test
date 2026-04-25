#!/system/bin/sh
mount -o rw,remount /system 2>/dev/null
rm -rf /system/app/ldAppStore 2>/dev/null
rm -rf /system/app/ldnews 2>/dev/null
file="/system/build.prop"
patch_p() { grep -v "^$1=" "$file" > "$file.tmp" && echo "$1=$2" >> "$file.tmp" && cat "$file.tmp" > "$file"; }
patch_p "ro.product.model" "Xiaomi 14 Ultra"
patch_p "ro.product.brand" "Xiaomi"
patch_p "ro.product.manufacturer" "Xiaomi"
patch_p "ro.product.cpu.abi" "arm64-v8a"
patch_p "ro.product.cpu.abilist" "arm64-v8a,armeabi-v7a,armeabi"
patch_p "ro.product.cpu.abilist32" "armeabi-v7a,armeabi"
patch_p "ro.product.cpu.abilist64" "arm64-v8a"
patch_p "ro.hardware.egl" "adreno"
patch_p "ro.hardware.vulkan" "adreno"
chmod 644 "$file"
