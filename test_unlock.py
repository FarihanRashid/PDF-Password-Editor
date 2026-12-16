import os, pathlib, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pikepdf
import unlock


def make(path, restricted=False):
    pdf = pikepdf.new(); pdf.add_blank_page()
    if restricted:
        pdf.save(path, encryption=pikepdf.Encryption(owner="owner-pw", user="", allow=pikepdf.Permissions(print_lowres=False, extract=False, modify_other=False)))
    else:
        pdf.save(path)


class Unlock(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=r"D:\ai\temp"); self.d = pathlib.Path(self.tmp.name)
    def tearDown(self):
        self.tmp.cleanup()

    def test_restrictions_removed_and_original_untouched(self):
        src = self.d / "a.pdf"; make(src, restricted=True)
        before = src.read_bytes()
        out = unlock.unlock(src)
        with pikepdf.open(out) as pdf:
            self.assertFalse(pdf.is_encrypted)
        self.assertEqual(src.read_bytes(), before)

    def test_never_overwrites(self):
        src = self.d / "a.pdf"; make(src)
        one, two = unlock.unlock(src), unlock.unlock(src)
        self.assertNotEqual(one, two); self.assertTrue(one.exists() and two.exists())

    def test_folder_mode_skips_our_outputs_and_non_pdfs(self):
        make(self.d / "a.pdf"); make(self.d / "b.pdf"); (self.d / "fake.pdf").write_text("not a pdf")
        self.assertEqual(unlock.main([str(self.d)]), 1)             # fake.pdf is refused
        self.assertEqual(len(list(self.d.glob("*_unlocked*.pdf"))), 2)
        self.assertEqual(unlock.main([str(self.d)]), 1)             # second run: the 2 outputs are not picked up again
        self.assertEqual(len(list(self.d.glob("*_unlocked*.pdf"))), 4)   # only a/b again (+ numbered), never *_unlocked_unlocked

    def test_needs_password_is_reported_not_guessed(self):
        src = self.d / "p.pdf"
        pdf = pikepdf.new(); pdf.add_blank_page(); pdf.save(src, encryption=pikepdf.Encryption(owner="o", user="secret"))
        self.assertEqual(unlock.main([str(src)]), 1)
        self.assertEqual(unlock.main([str(src), "--password", "secret"]), 0)
        self.assertEqual(unlock.main([str(src), "--password", "wrong"]), 1)


if __name__ == "__main__":
    unittest.main()
