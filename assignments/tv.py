# Task 3

# AI log: not used

class TVController:
    def __init__(self, channels):
        self.channels = channels
        self.current_index = 0

    def first_channel(self):
        self.current_index = 0
        return self.current_channel()

    def last_channel(self):
        self.current_index = len(self.channels) - 1
        return self.current_channel()

    def turn_channel(self, current_index):
        if current_index > len(self.channels) or (current_index - 1) < 0:
            return False
        self.current_index = current_index - 1
        return self.current_channel()

    def next_channel(self):
        self.current_index += 1
        if self.current_index >= len(self.channels):
            return self.first_channel()
        return self.current_channel()

    def previous_channel(self):
        self.current_index -= 1
        if self.current_index < 0:
            return self.last_channel()
        return self.current_channel()

    def current_channel(self):
        return self.channels[self.current_index]

    def exists(self, channel):
        if isinstance(channel, int):
            return 1 <= channel <= len(self.channels)
        if isinstance(channel, str):
            return channel in self.channels

        return False


CHANNELS = ["BBC", "Discovery", "TV1000"]

controller = TVController(CHANNELS)

assert controller.current_channel() == "BBC"
assert controller.first_channel() == "BBC"
assert controller.last_channel() == "TV1000"
assert controller.turn_channel(1) == "BBC"
assert controller.next_channel() == "Discovery"
assert controller.previous_channel() == "BBC"
assert controller.current_channel() == "BBC"

assert controller.exists(4) is False
assert controller.exists("BBC") is True
assert controller.exists(0) is False
assert controller.exists("Netflix") is False

# Boundary tests
assert controller.last_channel() == "TV1000"
assert controller.next_channel() == "BBC"
assert controller.previous_channel() == "TV1000"
assert controller.turn_channel(0) is False

print("All tests passed!")
