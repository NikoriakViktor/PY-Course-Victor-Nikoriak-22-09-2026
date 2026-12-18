# Task 4

# AI log: not used

class Playlist:
    def __init__(self, name):
        self.name = name
        # self.duration = 0 first bug
        self._songs = [] # Third bug self.__song -> self._song, protected -> private

    @property
    def name(self):
        return self._name # second bug self.name -> self._name

    @name.setter
    def name(self, value):
        if not value:
            raise ValueError("Playlist name can't be empty")
        self._name = value

    @property
    def duration(self):
        return sum(seconds for _, seconds in self._songs) # Third bug self.__song -> self._song, protected -> private

    def add(self, title, seconds):
        self._songs.append((title, seconds))

class PartyPlaylist(Playlist):
    def first_song(self):
        return self._songs[0] # Third bug self.__song -> self._song, protected -> private


# First bug
# AttributeError: property 'duration' of 'PartyPlaylist' object has no setter

# Second bug
# [Previous line repeated 996 more times]
# RecursionError: maximum recursion depth exceeded

# Third bug
# AttributeError: 'PartyPlaylist' object has no attribute '_PartyPlaylist__songs'. Did you mean: '_Playlist__songs'?


p = PartyPlaylist("Friday")
p.add("Song A", 200)
p.add("Song B", 180)
print(p.name, p.duration)
print(p.first_song())