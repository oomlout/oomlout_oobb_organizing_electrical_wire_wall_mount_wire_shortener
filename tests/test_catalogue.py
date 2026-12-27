import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import yaml

from working_populate import definitions,identity,definition
from working_readmes import routes,companion
from working_fit import wire_size,examples
from working_scad import source,compile_mesh,pieces


class Catalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = definitions()
        cls.designs = [p["oobb_details"] for p in cls.entries]

    def test_distinct_ids_and_pieces(self):
        self.assertEqual(147,len({identity(d) for d in self.designs}))
        self.assertEqual(198,sum(len(d["printed_pieces"]) for d in self.designs))
        for p in self.entries:
            keys = [spec["role"] for spec in p["oobb_details"]["printed_pieces"]]
            keys.extend(p["assembly_details"]["hardware"])
            self.assertCountEqual(keys,[key for step in p["assembly_details"]["steps"] for key in step["add"]])

    def test_reject_mismatched_path(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp)/"working.yaml"
            p.write_text(yaml.safe_dump(self.designs[0]))
            with self.assertRaises(ValueError):
                definition(p)

    def test_companions(self):
        caps = {identity(d) for d in self.designs if d["kind"]=="end_cap"}
        for d in self.designs:
            if d["kind"] in ("double","extender"):
                self.assertIn(companion(d),caps)

    def test_route_limits(self):
        for d in self.designs:
            if d["kind"]=="end_cap" and d["count"]:
                self.assertEqual(routes(d),examples(d).body_count)
                if d["count"]==4:
                    self.assertLess(wire_size(d),6.5)
                    self.assertEqual(4 if d["width"]==5 else 2,routes(d))

    def test_blank_floor(self):
        for width,height in [(5,5),(7,3)]:
            for depth,diameter in [(12,4),(12,8),(25,8)]:
                d = dict(width=width,height=height,depth=depth,diameter=diameter,kind="end_cap",count=0)
                base,cover = pieces(compile_mesh(source(d)),d)
                for body in (base,cover):
                    floor = body.vertices[(abs(body.vertices[:,0])<16)&(abs(body.vertices[:,1])<7)]
                    self.assertEqual(len(floor),0)
                    self.assertAlmostEqual(body.bounds[1,2],depth/2)
                self.assertTrue((abs(base.vertices[:,2]-1.5)<.0001).any())


if __name__=="__main__":
    unittest.main()
