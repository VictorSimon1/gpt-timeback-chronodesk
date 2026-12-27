import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from series import init, load, voicepath


class Episodes(unittest.TestCase):
    def test_example(self):
        ep = ROOT / "examples/series/episodes/E003"
        s = load(ep)
        self.assertEqual(s["number"], 3)
        self.assertEqual(s["duration"], 80)
        self.assertTrue(all(voicepath(ep, s, row).is_file() for row in s["dialogue"]))

    def test_blank(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init(root, 12, "测试")
            ep = root / "episodes/E012"
            self.assertEqual(load(ep)["dialogue"], [])
            with self.assertRaises(FileExistsError):
                init(root, 12, "覆盖")
            path = ep / "剧本.md"
            original = path.read_text(encoding="utf8")
            for value in [
                "|1|未知||内容|",
                "|1|对白|未配置|内容|",
                "|1|点击||2000,55|",
                "|1|发送||不能在片名发送|",
                "|0|桌面|||",
            ]:
                path.write_text(original.replace("|3|桌面|||", value), encoding="utf8")
                with self.assertRaises(ValueError):
                    load(ep)


if __name__ == "__main__":
    unittest.main()
