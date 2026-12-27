import sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from themes import BOTS, SYSTEMS, APPS
from series import load, init, save


class Themes(unittest.TestCase):
    def test_combinations(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            init(root, 1, "测试")
            ep = root / "episodes/E001"
            (ep / "剧本.md").write_text(
                "# 测试\n|0|桌面|||\n|1|AI|复核||\n"
                + "".join(
                    f"|{i}|{k}|测试||\n|{i}|重点||数据；结果|\n"
                    for i, k in enumerate(APPS, 2)
                )
                + "|6|结束|||\n",
                encoding="utf8",
            )
            for system in SYSTEMS:
                for bot in BOTS:
                    save(ep / "episode.json", dict(system=system, assistant=bot))
                    self.assertEqual(load(ep)["series"]["model"], BOTS[bot][1])
            save(ep / "episode.json", dict(system="oops"))
            with self.assertRaises(ValueError):
                load(ep)
