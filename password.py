import hashlib

pw = "admin5433"
hashed = hashlib.md5(pw.encode()).hexdigest()
print(hashed)


