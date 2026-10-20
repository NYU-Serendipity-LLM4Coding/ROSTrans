# ROSTrans

A benchmark of **108 real-world ROS1 → ROS2 migration tasks**, graded by whether the
translated package actually **builds and passes a runtime test suite** — not by text
similarity to a reference answer.

Each task is derived from a real ROS1 project (Husky, PR2, Stretch, TurtleBot3, CARLA,
PX4, MoveIt, Nav2 and others). A function or block in the original source is hollowed
out and replaced with a `TODO` marker. The model under test must produce the complete
ROS2 translation of that file.

| Level | Categories | Tasks | What it stresses |
| :--- | ---: | ---: | :--- |
| `interface_level` | 4 | 44 | publishers/subscribers, services, actions, parameters, custom msg/srv |
| `behavior_level` | 3 | 29 | perception → control loops, sensor processing, state machines |
| `system_level` | 4 | 35 | navigation, manipulation, multi-node systems, simulation integration |
| **total** | **11** | **108** | |

## Task layout

```
<level>/<category>/task_NNN_<name>/
├── ros1_code/              # INPUT: the hollowed ROS1 source shown to the model
│   └── source/             #   unhollowed ROS1 reference context
├── ros2_code/
│   └── source/             # ROS2 package scaffold -- PUT YOUR TRANSLATION HERE
├── tests/test_runtime_ros2.py   # runtime test: launches nodes, asserts behavior
├── Dockerfile_real         # reproducible build + run environment
└── metadata.md             # upstream source and task description
```

## How to run a task

1. Read the hollowed ROS1 source in `ros1_code/`. Each file that a model is responsible
   for translating appears directly under `ros1_code/` (a `_todo` suffix, where present,
   is stripped from the expected output filename).
2. Have your model produce the complete ROS2 translation of those file(s).
3. Write each translated file into `ros2_code/source/`, at the path the package's
   `CMakeLists.txt` / `package.xml` expects — that is, the same relative path the
   corresponding ROS1 file occupies (e.g. `src/foo.cpp`, `scripts/foo.py`, or the
   package root). `ros2_code/source/` already ships the rest of the package: build
   config, dependencies, custom `msg`/`srv`/`action` definitions and mock support
   files. Do not modify those.
4. Build and test:

   ```bash
   docker build -t groundtruth-base:humble -f docker/Dockerfile.base docker   # once, from repo root
   cd <level>/<category>/task_NNN_<name>
   docker build -t rostrans-task -f Dockerfile_real .
   docker run --rm --network none rostrans-task
   ```

A submission passes only if the package builds, pytest collects at least one test, and
nothing fails, errors, or is skipped. A skipped test counts as a failure.

`--network none` matters when running several tasks concurrently: without it, DDS
traffic multicasts between containers and tests interfere with each other.

## Status

**Upon paper release, a prebuilt Docker image and the full evaluation harness will be
released here.** A published image is also what keeps these tasks reproducible
long-term: `Dockerfile_real` installs ROS packages from the live apt repository, which
serves only the latest version of each package, so pinned versions drift out of
availability over time.

A prebuilt version of the base image (`groundtruth-base:humble`) will also ship with
that release, so you will not need to build it yourself.

One task, `interface_level/publisher_subscriber/task_010_husky_stress_test`, is known
not to be reliably scorable and should be excluded (107 scorable of 108).

## License

Distributed under the **GNU General Public License v3.0** (see `LICENSE`). GPL-3.0 is
required because the task corpus derives from real open-source ROS1 projects, some of
which are themselves GPL or LGPL licensed; a permissive license for the whole would not
have been compatible.

Most upstream code is BSD-3-Clause or Apache-2.0 (Willow Garage, Clearpath Robotics,
Open Source Robotics Foundation, InOrbit and others); a subset is GPL or LGPL. Original
copyright notices and license headers are preserved in place, and each task's
`metadata.md` records its upstream source. Per-file headers are authoritative.
