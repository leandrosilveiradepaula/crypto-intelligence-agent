"""D607 unit contract: entirely isolated, no systemd/network/root."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

p=Path(__file__).resolve().parents[1]/"deploy/vps/publish_n50_d605_code_only_d607.py"
spec=importlib.util.spec_from_file_location("d607",p)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class D607Tests(unittest.TestCase):
    def test_local_admin_gate(self):
        with patch.object(m.sys,"argv",["script","--confirm-n50-code-only",m.HOST,m.PIN]), patch.object(m.os,"getuid",return_value=1000,create=True),patch.object(m,"run",side_effect=AssertionError("must not run")):
            with self.assertRaisesRegex(m.Denied,"local_admin_terminal_required"):
                m.main()

    def test_timer_boundary_and_disabled_old_collectors(self):
        def prop(unit,key):
            if unit in m.SERVICES:return {"ActiveState":"inactive","MainPID":"0","ControlPID":"0"}[key]
            if unit in m.OLD_TIMERS:return {"ActiveState":"inactive","UnitFileState":"disabled"}[key]
            return {"ActiveState":"active","UnitFileState":"enabled","SubState":"waiting","NextElapseUSecRealtime":"fixture"}[key]
        for now,next_slot,reason in [(10000,10100,"next_real_slot_too_close"),(10800,14400,"hour_boundary"),(10000,10800,None)]:
            with patch.object(m,"prop",side_effect=prop),patch.object(m,"run",side_effect=lambda *a,**k:"yes" if "timedatectl" in a[0] else str(next_slot)),patch.object(m.time,"time",return_value=now):
                if reason:
                    with self.assertRaisesRegex(m.Denied,reason):m.idle()
                else:m.idle()

    def test_non_linux_is_denied_before_system_calls(self):
        with patch.object(m.sys,"argv",["script","--confirm-n50-code-only",m.HOST,m.PIN]), patch.object(m.sys,"platform","win32"), patch.object(m.os,"getuid",side_effect=AssertionError("not Linux"),create=True), patch.object(m,"run",side_effect=AssertionError("must not run")):
            with self.assertRaisesRegex(m.Denied,"local_admin_terminal_required"):
                m.main()

    @unittest.skipUnless(m.sys.platform == "linux", "D607 uses Linux ownership and atomic systemd drop-in semantics")
    def test_select_only_drop_and_rollback(self):
        for ok in (True,False):
            with tempfile.TemporaryDirectory() as t:
                d=Path(t)/"service.d"; f=d/"95-cia-d605-code-only.conf"
                calls=[]
                def prop(unit,key):
                    if key=="WorkingDirectory":return str(m.NEW if f.exists() and unit==m.UNIT else m.OLD)
                    if key=="DropInPaths":return str(f) if f.exists() else ""
                    if key=="NeedDaemonReload":return "no"
                    raise AssertionError(key)
                with patch.object(m,"DROP_DIR",d),patch.object(m,"DROP",f),patch.object(m,"baseline"),patch.object(m,"idle"),patch.object(m,"exact_units"),patch.object(m,"trusted_dir"),patch.object(m,"prop",side_effect=prop),patch.object(m,"contract",return_value={"x":ok}),patch.object(m,"run",side_effect=lambda *a,**kw:calls.append(a) or ""):
                    if ok:
                        m.select({"x":True})
                        self.assertEqual(f.read_bytes(),m.DROP_BYTES)
                        self.assertEqual(len(calls),1)
                    else:
                        with self.assertRaisesRegex(m.Denied,"effective_contract_changed"):m.select({"x":True})
                        self.assertFalse(d.exists())
                        self.assertEqual(len(calls),2)
                    self.assertTrue(all(x==("/usr/bin/systemctl","daemon-reload") for x in calls))

if __name__=="__main__":
    unittest.main()
