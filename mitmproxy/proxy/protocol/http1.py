from mitmproxy import http
from mitmproxy.proxy.protocol import http as httpbase
from mitmproxy.proxy.protocol.async_stream_body import AsyncStreamBody
from mitmproxy.net.http import http1
from mitmproxy.utils import human


class Http1Layer(httpbase._HttpTransmissionLayer):

    def __init__(self, ctx, mode):
        super().__init__(ctx)
        self.mode = mode

    def read_request_headers(self, flow):
        return http.HTTPRequest.wrap(
            http1.read_request_head(self.client_conn.rfile)
        )

    def read_request_body(self, request):
        expected_size = http1.expected_http_body_size(request)
        return http1.read_body(
            self.client_conn.rfile,
            expected_size,
            human.parse_size(self.config.options.body_size_limit)
        )

    def send_request_headers(self, request):
        headers = http1.assemble_request_head(request)
        self.server_conn.wfile.write(headers)
        self.server_conn.wfile.flush()

    def send_request_body(self, request, chunks):
        for chunk in http1.assemble_body(request.headers, chunks):
            self.server_conn.wfile.write(chunk)
            self.server_conn.wfile.flush()

    def send_request(self, request):
        self.server_conn.wfile.write(http1.assemble_request(request))
        self.server_conn.wfile.flush()

    def read_response_headers(self):
        resp = http1.read_response_head(self.server_conn.rfile)
        return http.HTTPResponse.wrap(resp)

    def read_response_body(self, request, response):
        expected_size = http1.expected_http_body_size(request, response)
        return http1.read_body(
            self.server_conn.rfile,
            expected_size,
            human.parse_size(self.config.options.body_size_limit)
        )

    def send_response_headers(self, response):
        raw = http1.assemble_response_head(response)
        self.client_conn.wfile.write(raw)
        self.client_conn.wfile.flush()

    def send_response_body(self, response, chunks):
        if isinstance(response.stream, AsyncStreamBody):
            async_body = response.stream
            async_body.loop.run_until_complete(self.assemble_body_async(response.headers, async_body))
        else:
            for chunk in http1.assemble_body(response.headers, chunks):
                self.client_conn.wfile.write(chunk)
                self.client_conn.wfile.flush()

    async def assemble_body_async(self, headers, async_body):
        try:
            async with async_body.owner:
                if "chunked" in headers.get("transfer-encoding", "").lower():
                    async for chunk in async_body.chunks:
                        if chunk:
                            chunk = async_body.filter(chunk)
                            if chunk is None or len(chunk) == 0:
                                continue
                            self.client_conn.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
                            self.client_conn.wfile.flush()
                    chunk = async_body.filter_last()
                    if chunk and len(chunk) > 0:
                        self.client_conn.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
                        self.client_conn.wfile.flush()
                    self.client_conn.wfile.write(b"0\r\n\r\n")
                    self.client_conn.wfile.flush()
                else:
                    async for chunk in async_body.chunks:
                        self.client_conn.wfile.write(chunk)
                        self.client_conn.wfile.flush()
        finally:
            async_body.cleanup()

    def check_close_connection(self, flow):
        request_close = http1.connection_close(
            flow.request.http_version,
            flow.request.headers
        )
        response_close = http1.connection_close(
            flow.response.http_version,
            flow.response.headers
        )
        read_until_eof = http1.expected_http_body_size(flow.request, flow.response) == -1
        close_connection = request_close or response_close or read_until_eof
        if flow.request.first_line_format == "authority" and flow.response.status_code == 200:
            # Workaround for https://github.com/mitmproxy/mitmproxy/issues/313:
            # Charles Proxy sends a CONNECT response with HTTP/1.0
            # and no Content-Length header

            return False
        return close_connection

    def __call__(self):
        layer = httpbase.HttpLayer(self, self.mode)
        layer()
