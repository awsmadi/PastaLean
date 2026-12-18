"""`str.encode` gives bytes: `len` of the result counts bytes, it prints as a bytes literal, and
`hashlib.md5` digests it."""
import hashlib


def md5_hex(text: str) -> str:
    m = hashlib.md5()
    m.update(text.encode("utf-8"))
    return m.hexdigest()


def main():
    print(md5_hex(""))
    print(md5_hex("abc"))
    print(md5_hex("Hello world"))
    print(len("abc".encode("utf-8")))
    print(len(chr(233).encode("utf-8")))
    print(len(chr(0x20AC).encode("utf-8")))
    print("ab".encode("utf-8"))


if __name__ == "__main__":
    main()
