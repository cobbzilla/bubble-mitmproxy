

class AsyncStreamBody:

    loop = None
    owner = None
    chunks = None
    finalize = None

    def __init__(self, owner, chunks=None, loop=None, finalize=None):
        self.owner = owner
        self.chunks = chunks
        self.loop = loop
        self.finalize = finalize

    def cleanup(self):
        if self.finalize:
            self.finalize()
