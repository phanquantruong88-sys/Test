
        send('>>> BẮT ĐẦU NẠP MÃ TÀNG HÌNH (SAFE MODE) <<<');
        try {
            var p_sysprop = Module.findExportByName('libc.so', '__system_property_get');
            if (p_sysprop) {
                Interceptor.attach(p_sysprop, {
                    onEnter: function(args) { this.n = args[0]; this.v = args[1]; },
                    onLeave: function(retval) {
                        try {
                            if (this.n.isNull() || this.v.isNull()) return;
                            var name = Memory.readUtf8String(this.n);
                            if (name) {
                                if (name.indexOf('qemu') !== -1 || name.indexOf('vbox') !== -1) { Memory.writeUtf8String(this.v, '0'); }
                                else if (name === 'ro.hardware') { Memory.writeUtf8String(this.v, 'qcom'); }
                                else if (name === 'ro.board.platform') { Memory.writeUtf8String(this.v, 'qcom'); }
                                else if (name === 'ro.soc.model') { Memory.writeUtf8String(this.v, 'Snapdragon8Gen3'); }
                            }
                        } catch(e) {}
                    }
                });
            }
        } catch(err) { }

        var javaTimer = setInterval(function() {
            if (typeof Java !== 'undefined' && Java.available) {
                clearInterval(javaTimer);
                try {
                    Java.perform(function() {
                        var File = Java.use('java.io.File');
                        File.exists.overload().implementation = function() {
                            var path = this.getAbsolutePath();
                            if (path) {
                                var s = path.toLowerCase();
                                var bad = ['su', 'magisk', 'frida', 'qemu', 'vbox', 'leidian', 'microvirt'];
                                for (var i = 0; i < bad.length; i++) { if (s.indexOf(bad[i]) !== -1) return false; }
                            }
                            return this.exists();
                        };
                        send('[+] Tàng hình File Root thành công 100%!');
                    });
                } catch(e) {}
            }
        }, 500);
        