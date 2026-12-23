"""Draw the pictures used in my project repositories: python repos.py output_folder"""
import sys
from pathlib import Path

import scenes
import theme


def main(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, colors in (("light", theme.rules(theme.LIGHT)), ("dark", theme.rules(theme.DARK))):
        (folder / f"so101-{name}.svg").write_text(scenes.so101(colors), encoding="utf-8")
        drawing, worst = scenes.lab(colors)
        (folder / f"lab-{name}.svg").write_text(drawing, encoding="utf-8")
        (folder / f"ros2-{name}.svg").write_text(scenes.ros(colors), encoding="utf-8")
    print(f"PID path error: {worst:.4f} m (MATLAB prints 0.0118 m)")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
