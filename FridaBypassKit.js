Java.perform(function() {
    var libc = Module.findBaseAddress("libc.so");
    if (libc) {
        var system_property_get = Module.findExportByName("libc.so", "__system_property_get");
        if (system_property_get) {
            Interceptor.attach(system_property_get, {
                onEnter: function(args) { this.name = Memory.readCString(args[0]); this.ret = args[1]; },
                onLeave: function(retval) {
                    if (this.name) {
                        if (this.name.indexOf("qemu") > -1 || this.name.indexOf("vbox") > -1) Memory.writeUtf8String(this.ret, "0");
                        else if (this.name === "ro.hardware") Memory.writeUtf8String(this.ret, "qcom");
                    }
                }
            });
        }
        var openPtr = Module.findExportByName("libc.so", "open");
        if (openPtr) {
            Interceptor.attach(openPtr, {
                onEnter: function(args) { this.path = Memory.readCString(args[0]); },
                onLeave: function(retval) {
                    if (this.path && (this.path.indexOf("qemu") > -1 || this.path.indexOf("vbox") > -1 || this.path.indexOf("frida") > -1 || this.path.indexOf("su") > -1)) retval.replace(-1); 
                }
            });
        }
    }
    var File = Java.use("java.io.File");
    var rootPaths = ["/system/app/Superuser.apk", "/sbin/su", "/system/bin/su", "magisk", "frida", "qemu", "vbox"];
    File.exists.implementation = function() {
        var path = this.getAbsolutePath();
        for (var i = 0; i < rootPaths.length; i++) { if (path.indexOf(rootPaths[i]) > -1) return false; }
        return this.exists();
    };
    var SystemProperties = Java.use("android.os.SystemProperties");
    SystemProperties.get.overload('java.lang.String').implementation = function(key) {
        if (key === "ro.kernel.qemu" || key === "ro.boot.qemu" || key === "ro.hardware.qemu") return "0";
        if (key === "ro.hardware") return "qcom";
        return this.get(key);
    };
    var Debug = Java.use("android.os.Debug");
    Debug.isDebuggerConnected.implementation = function() { return false; };
});