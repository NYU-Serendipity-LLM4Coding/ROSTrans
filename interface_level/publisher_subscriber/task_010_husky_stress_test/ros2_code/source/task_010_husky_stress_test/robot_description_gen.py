"""Stands in for the `xacro` CLI, which is not installed in this sandboxed
groundtruth environment (and this package cannot add system packages to the
shared base image). Extracts the `husky_robot_gazebo` macro body straight out
of husky.gazebo.xacro and wraps it in a minimal <robot> so it is valid URDF.

This is invoked as a real subprocess from the launch file's Command
substitution -- robot_description is still generated dynamically at launch
time from the shipped husky.gazebo.xacro file, not hardcoded in the .py.
"""

import re
import sys


def generate(xacro_path: str) -> str:
    content = open(xacro_path, encoding="utf-8").read()
    match = re.search(
        r'<xacro:macro\s+name="husky_robot_gazebo"\s*>(.*?)</xacro:macro>',
        content, re.DOTALL,
    )
    if not match:
        raise RuntimeError(f"could not find husky_robot_gazebo macro body in {xacro_path}")
    body = match.group(1).strip()
    return (
        '<?xml version="1.0"?>\n'
        '<robot name="husky">\n'
        '  <link name="base_link"/>\n'
        f'{body}\n'
        '</robot>\n'
    )


def main():
    if len(sys.argv) != 2:
        print("usage: generate_robot_description <path-to-husky.gazebo.xacro>", file=sys.stderr)
        sys.exit(1)
    sys.stdout.write(generate(sys.argv[1]))


if __name__ == '__main__':
    main()
