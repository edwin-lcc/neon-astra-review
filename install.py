"""Install only the skill and its two helper scripts. Never overwrite an existing skill."""
from pathlib import Path
import shutil

source = Path(__file__).resolve().parent
target = Path.home() / ".gemini/config/skills/neon-astra-review"
files = ("SKILL.md", "scripts/review.py", "scripts/demo.py")
if not all((source / name).is_file() for name in files):
    raise SystemExit("缺少技能文件，请下载完整仓库。")
if target.exists() or target.is_symlink():
    raise SystemExit(f"已有同名目录，未覆盖。请先检查并备份 {target}")
target.mkdir(parents=True)
(target / "scripts").mkdir()
for name in files:
    shutil.copyfile(source / name, target / name)
print(f"已安装到 {target}，请在 Antigravity 新建本地对话。")
