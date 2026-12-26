# Task 2
from site import PREFIXES


# AI log: not used

class User:
    PREFIX_PUNCTUATION = "_.-"
    DOMAIN_PUNCTUATION = "-."

    def __init__(self, name, email):
        self.name = name
        if User.validate(email):
            self.email = email
        else:
            raise ValueError("Not valid email")

    @classmethod
    def validate(cls, email):
        if not isinstance(email, str):
            return False
        if not email.count("@") == 1:
            return False
        prefix, domain = email.split("@")
        if not (prefix and domain):
            return False
        if not (prefix.isascii() and domain.isascii()):
            return False
        if not (prefix[0].isalnum() and prefix[-1].isalnum()):
            return False
        for ch in range(0, len(prefix) - 1):
            if not (prefix[ch].isalnum() or prefix[ch] in cls.PREFIX_PUNCTUATION):
                return False
            if prefix[ch] in cls.PREFIX_PUNCTUATION and prefix[ch + 1] in cls.PREFIX_PUNCTUATION:
                return False

        for ch in range(0,len(domain) - 1):
            if not (domain[ch].isalnum() or domain[ch] in User.DOMAIN_PUNCTUATION):
                return False
            if domain[ch] in cls.DOMAIN_PUNCTUATION and domain[ch + 1] in cls.DOMAIN_PUNCTUATION:
                return False

        if len(domain.split(".")) < 2:
            return False
        for ch in domain.split("."):
            if not ch:
                return False
            if not (ch[0].isalnum() and ch[-1].isalnum()):
                return False

        if len(domain.split(".")[-1]) < 2:
            return False


        return True


assert User.validate("abc.def@mail.com") is True
assert User.validate("abc-@mail.com") is False
assert User.validate("abc..def@mail.com") is False
assert User.validate("abc.def@mail.c") is False
User("Ira", "ira@@mail.com")   # ValueError



# Я выбрал этот метод потому что мне нужно было работать с самим классом, а также с атрибутами класса,
# также теперь метод класса можно вызывать без создания обьекта, также выбор пал на него из за того что
# валидация должна проходить до записи в экземпляр класса класса
