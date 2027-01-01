"""Local encrypted key vault stub.

Design: passphrase -> PBKDF2-HMAC-SHA256 -> separate encryption/MAC keys;
keystream from HMAC counter mode; encrypt-then-MAC. Keys stay on this machine,
encrypted at rest, never uploaded. Production builds should swap the stream
construction for AES-GCM/ChaCha20-Poly1305 from a vetted library.
"""
import base64, hashlib, hmac, json, os
def _keys(passphrase,salt):
    dk=hashlib.pbkdf2_hmac("sha256",passphrase.encode(),salt,200_000,dklen=64)
    return dk[:32],dk[32:]
def _stream(key,nonce,n):
    out=b""; i=0
    while len(out)<n:
        out+=hmac.new(key,nonce+i.to_bytes(4,"big"),hashlib.sha256).digest(); i+=1
    return out[:n]
def encrypt(passphrase,data:dict)->str:
    salt,nonce=os.urandom(16),os.urandom(16); ek,mk=_keys(passphrase,salt)
    plain=json.dumps(data).encode(); ct=bytes(a^b for a,b in zip(plain,_stream(ek,nonce,len(plain))))
    tag=hmac.new(mk,salt+nonce+ct,hashlib.sha256).digest()
    return base64.b64encode(salt+nonce+tag+ct).decode()
def decrypt(passphrase,blob:str)->dict:
    raw=base64.b64decode(blob); salt,nonce,tag,ct=raw[:16],raw[16:32],raw[32:64],raw[64:]
    ek,mk=_keys(passphrase,salt)
    if not hmac.compare_digest(tag,hmac.new(mk,salt+nonce+ct,hashlib.sha256).digest()):
        raise ValueError("vault authentication failed")
    return json.loads(bytes(a^b for a,b in zip(ct,_stream(ek,nonce,len(ct)))))
