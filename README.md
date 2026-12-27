<img src="assets/drawing.svg" width="100%" alt="Engineering drawing sheet for Pranav Kolekar, Robotics Software Engineer: side elevation, plan and end view of a mobile manipulator (MiR100 base, Doosan A0509 arm) traced from URDF geometry, with a revision table listing roles from 2023 to 2026. The arm moves a tote between two slots on the deck." />

Robotics software engineer at **Neural Foundry** in Hyderabad. I build digital twins in NVIDIA Isaac Sim and the ROS 2 software that takes robots from simulation onto real hardware.

[Portfolio](https://www.pranavkolekar.is-a.dev) · [LinkedIn](https://linkedin.com/in/pranav-kolekar) · [Email](mailto:pranavkolekar13@gmail.com) · [CV](https://www.pranavkolekar.is-a.dev/CV_Pranav_Kolekar.pdf)

### Now

- Building a firmware-in-the-loop digital twin: an Isaac Sim extension that runs real device firmware for an 8-device lab-automation cell, in the cloud.
- Training a Doosan A0509 in Isaac Lab, one gated phase at a time ([Isaaclab](https://github.com/pranavk-2003/Isaaclab)).

### Activity

<img src="assets/stats.svg" width="100%" alt="Activity record for the last 52 weeks: contribution calendar, weekly contributions plot, contribution and pull request counts, streaks and languages. Regenerated daily." />

### Results

| Result | What it was |
|---|---|
| **~10&nbsp;m** | A stale world anchor inside an Isaac Sim tool joint. NVIDIA confirmed the 5.1 bug. |
| **6&nbsp;→&nbsp;15&nbsp;Hz** | A camera stream restored by changing the topic's DDS QoS, not the camera. |
| **~4&nbsp;cores** | Per Isaac Sim instance on an L40S: the CPU ceiling (120 → 8 fps at 8 instances) that set hardware sizing. |
| **4.5&nbsp;mm** | Mean position error of a PPO reach policy on a 6-DOF arm. |
| **50+** | Teleop demonstrations behind ACT and Diffusion Policy models that ran on hardware. |
| **Merged** | An upstream fix for phantom floor collisions in Nav2's simulation. |

### Selected work

- **[ros2-assembly-autonomy](https://github.com/pranavk-2003/ros2-assembly-autonomy)** · Recipe-driven assembly with a simulated UR5e. Swap the JSON recipe and the same code plans, executes and verifies all 13 steps. ROS 2 Jazzy, MoveIt 2, cuRobo, Gazebo.
- **[Isaaclab](https://github.com/pranavk-2003/Isaaclab)** · A Doosan A0509 with a two-finger gripper in Isaac Lab, built up in phases with a pass/fail gate at each. So far: 20/20 grasp-and-lift trials held, and a PPO reach policy at 4.5 mm mean position error.
- **[F1tenth](https://github.com/pranavk-2003/F1tenth)** · ROS 2 racing stack: ros2_control VESC interface, SLAM, AMCL and Nav2 Regulated Pure Pursuit. Autoware with NDT localisation on the same car ([AutowareForF1tenth](https://github.com/pranavk-2003/AutowareForF1tenth)).
- **[nav2_pose_saver](https://github.com/pranavk-2003/nav2_pose_saver)** · Keeps a robot's pose across restarts with periodic, atomic saves.
- **[RL](https://github.com/pranavk-2003/RL)** · In progress: SAC in MuJoCo for a MyCobot 280, with a ROS 2 bridge to the real arm planned next.

### Hardware

Robots I have written software for. Each sheet is traced from the robot's own model, and every motion turns the real joints about their real pivots.

<a href="https://www.pranavkolekar.is-a.dev"><img src="assets/sheet-go2.svg" width="49%" alt="Sheet 2: Unitree Go2 quadruped in side elevation, 715 by 377 mm, trotting in place. ROS 2 SDK over WebRTC and CycloneDDS, Nxtwave 2025." /></a> <a href="https://github.com/pranavk-2003/AutowareForF1tenth"><img src="assets/sheet-f1tenth.svg" width="49%" alt="Sheet 3: F1TENTH race car, side and end elevations, and a plan view of the car lapping a track with pure-pursuit steering. Autoware, Nxtwave 2025." /></a>
<a href="https://www.pranavkolekar.is-a.dev"><img src="assets/sheet-so100.svg" width="49%" alt="Sheet 4: two SO-ARM100 arms. The follower copies the leader's joint states a moment later and moves a cube: LeRobot teleoperation, 50+ demonstrations, Nxtwave 2025." /></a> <a href="https://github.com/pranavk-2003/Isaaclab"><img src="assets/sheet-a0509.svg" width="49%" alt="Sheet 5: Doosan A0509 arm moving its flange to a series of target poses, as in the Isaac Lab reach task. Personal project, 2026." /></a>

### Field notes

Bugs I traced to the root cause, written up:

- [The robot that flew off on spawn](https://www.pranavkolekar.is-a.dev/work/isaac-sim-usd-fly-off): a suction joint with no `body1` baked a ~10 m world anchor into the asset.
- [Camera stream under 6 Hz](https://www.pranavkolekar.is-a.dev/work/camera-stream-qos): Best Effort QoS dropped frames whenever the machine was under load.
- [A gantry that missed its deadlines](https://www.pranavkolekar.is-a.dev/work/gantry-goal-timing): setpoints overran the control period until step timing moved into the microcontroller.
- [Phantom floor collisions in Nav2](https://www.pranavkolekar.is-a.dev/work/nav2-false-collisions): max-range LiDAR rays registered as floor hits; fixed upstream.

```text
           @@@@@%      #%@@%%-
           %%#%*==--:....=++=:.
           #*-.....        --:.
          %%*.              ::.
          @#-.
         @%+.
       @@@%%%%-
      *#%%##*-.
        .:**+:.         #@@@
        @@#*+-:%@@@@@@@@@@@@@@@@@%@
@@@@@@@@%%@%#**##%@%%%#######*#***+++-
*###%@@@@@@%#*****+++++====--:::.:....
####*****##*=:...............::---=+=-
**%%%%%%%##+:.::--=------------:::...
 #:*****==##==:::..............::.
  .:-++=..*-::.:: +:........  ....
          :...        .
```

### Experience

- **Neural Foundry** · Robotics Software Engineer · Feb 2026 – now
- **Nxtwave Disruptive Technologies** · Robotics Software Engineer · Jun 2025 – Jan 2026
- **Ondroid** · Robotics Developer (contract) · Feb 2025 – Jan 2026
- **M.E.S. Wadia College of Engineering** · Robotics Lead, ABU Robocon 2024 · Feb – Jul 2024

Before that: electronics intern at Canspirit AI and embedded systems developer at Indkarta LLP. B.E. in Electronics & Telecommunications, Pune, 2025.

I was invited to test [Physicl Studio](https://lnkd.in/p/dYypffRC) during its closed beta and to share product feedback and feature suggestions with the team.

**Stack:** Python, C/C++, ROS 2, Nav2, Isaac Sim, OpenUSD. Also ros2_control, Autoware, LeRobot, Gazebo, OpenCV, Docker, CUDA.

<img src="assets/go2-text.svg" width="480" alt="Unitree Go2 quadruped trotting, drawn in text characters." />

<sub>The drawings and the text robots are generated from each robot's meshes by the scripts in <a href="scripts">scripts/</a>, and hold still if your system asks for reduced motion. Model credits and licences in <a href="CREDITS.md">CREDITS.md</a>.</sub>
