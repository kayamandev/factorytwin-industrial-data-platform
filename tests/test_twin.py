import unittest
import json
from factorytwin.simulator import generate,json_lines
from factorytwin.twin import journal,rebuild,risk

class TwinTests(unittest.TestCase):
    def test_replay_and_late(self):
        events=generate()
        records,counts,_=journal(json_lines(events).splitlines())
        self.assertEqual(counts["accepted"],16)
        self.assertEqual(counts["duplicate"],1)
        self.assertGreater(counts["late"],0)
        self.assertEqual(rebuild(records),rebuild(list(reversed(records))))
    def test_fault_review(self):
        records,_,_=journal(json_lines(generate()).splitlines())
        states={x["machine_id"]:x for x in rebuild(records)}
        self.assertTrue(states["motor-02"]["review_recommended"])
        self.assertFalse(states["press-01"]["review_recommended"])
        self.assertEqual(states["motor-02"]["stopped_readings"],1)
    def test_conflict_and_invalid(self):
        first=generate()[0]
        other=dict(first,temperature_c=100)
        invalid=dict(first,event_id="bad",vibration_mm_s=-1)
        _,counts,dead=journal([json.dumps(first),json.dumps(other),json.dumps(invalid),"bad-json"])
        self.assertEqual(counts["conflict"],1)
        self.assertEqual(counts["invalid"],2)
        self.assertEqual(len(dead),3)
    def test_risk_bounds(self):
        self.assertEqual(risk(30,0),0)
        self.assertEqual(risk(160,40),100)
if __name__=="__main__":
    unittest.main()
