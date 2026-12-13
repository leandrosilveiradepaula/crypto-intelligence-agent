"""D666 resume coordinator: fail-closed admin unit isolation."""
from unittest import TestCase
from scripts.continue_j3_return_research_d666 import own_admin_unit,other_admin_units

OWN="agente-financeiro-admin-"+"a"*32+".service"
OTHER="agente-financeiro-admin-"+"b"*32+".service"

class AdminGuard(TestCase):
    def test_select_only_actual_cgroup_unit(self):
        self.assertEqual(own_admin_unit("0::/system.slice/"+OWN+"\n"),OWN)
        with self.assertRaises(RuntimeError):own_admin_unit("0::/user.slice/session.scope\n")
        with self.assertRaises(RuntimeError):own_admin_unit("0::/system.slice/"+OWN+"/"+OTHER+"\n")

    def test_preserve_all_competing_units(self):
        own=OWN+" loaded active running audited owner"
        other=OTHER+" loaded activating start audited owner"
        self.assertEqual(other_admin_units(own+"\n"+other,OWN),other)
        self.assertEqual(other_admin_units(own,OWN),"")
        with self.assertRaises(RuntimeError):other_admin_units(other,OWN)
        with self.assertRaises(RuntimeError):other_admin_units(own+"\n"+own,OWN)
