

class AsyncStreamBody:

    loop = None
    owner = None
    chunks = None
    filter_chunk = None
    finalize = None

    def __init__(self, owner, chunks=None, loop=None, filter_chunk=None, finalize=None):
        self.owner = owner
        self.chunks = chunks
        self.loop = loop
        self.filter_chunk = filter_chunk
        self.finalize = finalize

    def filter(self, chunk):
        if self.filter_chunk:
            return self.filter_chunk(chunk, False)
        return chunk

    def filter_last(self):
        if self.filter_chunk:
            return self.filter_chunk(None, True)
        return None

    def cleanup(self):
        if self.finalize:
            self.finalize()
