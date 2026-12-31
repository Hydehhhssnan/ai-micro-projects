import unittest
import tempfile
import json
import os
from main import compare_dicts, generate_report, load_json

class TestJsonDiff(unittest.TestCase):
    def test_identical_dicts(self):
        d = {"a": 1, "b": {"c": 2}}
        diffs = compare_dicts(d, d)
        self.assertFalse(any(diffs.values()))
        
    def test_add_remove_modify(self):
        d1 = {"a": 1, "b": 2, "nested": {"x": 10}}
        d2 = {"a": 1, "b": 3, "c": 4, "nested": {"x": 10, "y": 20}}
        
        diffs = compare_dicts(d1, d2)
        self.assertIn("c", diffs["added"])
        self.assertIn("b", diffs["modified"])
        self.assertIn("nested.y", diffs["added"])
        
    def test_file_loading_and_report(self):
        data1 = {"version": "1.0", "features": [1, 2]}
        data2 = {"version": "1.1", "features": [1, 2], "debug": True}
        
        with tempfile.NamedTemporaryFile(delete=False, mode='w', encoding='utf-8') as tf1, \
             tempfile.NamedTemporaryFile(delete=False, mode='w', encoding='utf-8') as tf2:
            json.dump(data1, tf1)
            tf1_name = tf1.name
            json.dump(data2, tf2)
            tf2_name = tf2.name
            
        try:
            d1 = load_json(tf1_name)
            d2 = load_json(tf2_name)
            diffs = compare_dicts(d1, d2)
            report = generate_report(diffs)
            
            self.assertIn("debug", report)
            self.assertIn("version", report)
        finally:
            os.unlink(tf1_name)
            os.unlink(tf2_name)

    def test_non_dict_root(self):
        diffs = compare_dicts([1, 2], [1, 3])
        self.assertIn("root", diffs["modified"])

    def test_malformed_json_handling(self):
        with tempfile.NamedTemporaryFile(delete=False, mode='w', encoding='utf-8') as tf:
            tf.write("{ invalid json ")
            tf_name = tf.name
            
        try:
            with self.assertRaises(SystemExit):
                load_json(tf_name)
        finally:
            os.unlink(tf_name)

if __name__ == "__main__":
    unittest.main()
