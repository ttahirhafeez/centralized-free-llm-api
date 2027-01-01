import os, sys, unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from router.server import chat
from vault.vault import encrypt,decrypt
from radar.radar import propose
P=[{"name":"FailFirst","base_url":"https://example.invalid/v1","models":["m1"],"env_key":"X1","keyless":True},
   {"name":"GoodSecond","base_url":"https://example.invalid/v1","models":["m2"],"env_key":"X2","keyless":True}]
def mock(p,payload):
    if p["name"]=="FailFirst": raise RuntimeError("quota exhausted")
    return {"choices":[{"message":{"content":"ok"}}],"usage":{"total_tokens":5}}
class T(unittest.TestCase):
    def test_auto_failover(self):
        r=chat({"model":"auto","messages":[]},mock=mock,providers=P)
        self.assertEqual(r["provider"],"GoodSecond")
    def test_vault_roundtrip(self):
        blob=encrypt("correct horse",{"PROVIDER_X_KEY":"dummy-value"})
        self.assertEqual(decrypt("correct horse",blob)["PROVIDER_X_KEY"],"dummy-value")
        with self.assertRaises(ValueError): decrypt("wrong",blob)
    def test_radar_filters(self):
        props=propose([{"name":"NewFree","free_limits":"100/day"},{"name":"Cardy","free_limits":"trial","requires_card":True},{"name":"Groq","free_limits":"x"}],[{"name":"Groq"}])
        self.assertEqual([p["name"] for p in props],["NewFree"])
if __name__=="__main__": unittest.main()
