from mitmproxy import exceptions
from mitmproxy import platform
from mitmproxy.proxy import protocol
from bubble_config import bubble_sage_ip4

import subprocess

LOCAL_IPS = subprocess.run(['hostname', '-I'], stdout=subprocess.PIPE).stdout.decode().split()


class TransparentProxy(protocol.Layer, protocol.ServerConnectionMixin):

    def __init__(self, ctx):
        super().__init__(ctx)

    def __call__(self):
        # Avoid infinite recursion if we try to transparently proxy to ourself
        if self.client_conn.address[0] in LOCAL_IPS:
            # This request must be a health check, or else it's an error
            # we need a legitimate IP, so we use the sage IP, port does not matter, we will never make the connection
            self.server_conn.address = (bubble_sage_ip4, 65535)
        else:
            try:
                self.server_conn.address = platform.original_addr(self.client_conn.connection)
            except Exception as e:
                raise exceptions.ProtocolException("Transparent mode failure: %s" % repr(e))
        layer = self.ctx.next_layer(self)
        try:
            layer()
        finally:
            if self.server_conn.connected():
                self.disconnect()
