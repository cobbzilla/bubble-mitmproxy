
class RequestCapture:
    def __init__(self):
        pass

    def capture(self, chunks):
        raise NotImplementedError('subclass must override capture_chunks')
