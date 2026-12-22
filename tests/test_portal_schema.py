import json
import unittest
from tools.portal_schema import summarize, structure

class PortalSchemaTests(unittest.TestCase):
    def test_har_output_excludes_credentials_and_values(self):
        har={"log":{"entries":[
            {"request":{"method":"GET","url":"https://www.telekom.de/mein-magenta-kundencenter/api/oaw/contractdetails/123456789?token=VERYSECRET","headers":[{"name":"Cookie","value":"PRIVATECOOKIE"}]},
             "response":{"status":200,"content":{"mimeType":"application/json","text":json.dumps({"contractId":"123456789","name":"Secret Person","01711234567":{"price":45.3},"status":"active","my.email@example.org":"SECRET"})}}}
        ]}}
        result=json.dumps(summarize(har))
        self.assertIn("contractdetails/<segment>",result)
        self.assertIn("contractId",result)
        self.assertIn("string",result)
        for forbidden in ("123456789","VERYSECRET","PRIVATECOOKIE","Secret Person","01711234567","45.3","active","my.email@example.org","SECRET"):
            self.assertNotIn(forbidden,result)
    def test_reject_other_origins_and_auth_and_write_requests(self):
        entries=[]
        for url,method in [("https://evil.tld/mein-magenta-kundencenter/api/oaw/contracts","GET"),("https://www.telekom.de.evil.tld/mein-magenta-kundencenter/api/oaw/contracts","GET"),("https://www.telekom.de/mein-magenta-kundencenter/api/login","GET"),("https://www.telekom.de/mein-magenta-kundencenter/api/oaw/contracts","POST")]:
            entries.append({"request":{"method":method,"url":url},"response":{"status":200}})
        self.assertEqual(summarize({"log":{"entries":entries}})["endpoints"],[])
    def test_types_only(self):
        self.assertEqual(structure({"price":4,"amount":None,"available":True}),{"price":"number","amount":"null","available":"boolean"})

if __name__=="__main__":
    unittest.main()
