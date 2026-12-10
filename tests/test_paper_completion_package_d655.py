"""D655 publication contract: no host mutations in tests."""
import importlib.util
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d655",ROOT/"deploy/vps/publish_d655_completion_once.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class CompletionPackage(TestCase):
    def test_only_forward_phases(self):
        self.assertEqual([m.phase(x) for x in ((False,False,False),(True,False,False),
            (True,True,False),(True,True,True))],[0,1,2,3])
        for flags in ((False,True,False),(False,False,True),(True,False,True),(False,True,True)):
            with self.assertRaises(m.Stop):m.phase(flags)

    def test_exact_delta_requires_reviewed_blob_and_no_addition(self):
        a={"x":("100644","a"*40),"y":("100644","b"*40)}
        b={**a,"x":("100644","c"*40)}
        self.assertEqual(m.exact_delta(a,b,{"x":"c"*40}),{"x"})
        for bad in ({**b,"z":("100644","d"*40)}, {**b,"x":("100644","d"*40)},
                    {**b,"y":("100755","b"*40)}):
            with self.assertRaises(m.Stop):m.exact_delta(a,bad,{"x":"c"*40})

    def test_replaces_only_work_directory(self):
        raw=("[Service]\nWorkingDirectory="+str(m.OLD_MOTOR)+"\nExecStart=/usr/bin/true\n").encode()
        self.assertEqual(m.replace_work(raw,m.OLD_MOTOR,m.MOTOR),
                         raw.replace(str(m.OLD_MOTOR).encode(),str(m.MOTOR).encode()))
        with self.assertRaises(m.Stop):m.replace_work(raw+raw,m.OLD_MOTOR,m.MOTOR)

    def test_gate_precedes_loader(self):
        with patch.object(m,"gate",side_effect=m.Stop("not_local")),patch.object(m,"load_helper") as load:
            self.assertEqual(m.main(["--confirm-completion-paper","srv1319424",m.PACKAGE,m.PACKAGE_TREE]),65)
            load.assert_not_called()
