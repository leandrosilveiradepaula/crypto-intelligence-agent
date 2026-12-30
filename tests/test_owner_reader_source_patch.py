import unittest

from deploy.vps.owner_reader_source_patch import patch_owner_reader


class OwnerReaderSourcePatchTests(unittest.TestCase):
    def test_transforms_exact_guards_and_refuses_unsafe_inputs(self):
        source = ('WS_D323_CODE = "/old/path"\n'
                  'def guard(root, script, owner, stat):\n'
                  '    return (root.st_uid != owner or\n'
                  '            stat.S_IMODE(root.st_mode) != 0o700 or\n'
                  '            script.st_uid != owner)\n')
        patched = patch_owner_reader(source, '/opt/example-reader')
        self.assertIn('WS_D323_CODE = "/opt/example-reader"', patched)
        self.assertIn('root.st_uid != 0', patched)
        self.assertIn('script.st_uid != 0', patched)
        with self.assertRaises(ValueError):
            patch_owner_reader(source, '/opt/../invalid')
        with self.assertRaises(ValueError):
            patch_owner_reader(source.replace('script.st_uid != owner', 'False'), '/opt/example')
