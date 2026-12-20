<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:05060a,55:0b2e3a,100:23e5ff&height=210&section=header&text=Pranav%20Kolekar&fontSize=58&fontColor=e8ecf5&fontAlignY=36&animation=fadeIn&desc=Robotics%20Software%20Engineer%20%C2%B7%20Physical%20AI%20and%20Sim-to-Real&descSize=18&descAlignY=58&descColor=9fb3c8" width="100%" alt="Pranav Kolekar, Robotics Software Engineer" />

<a href="https://www.pranavkolekar.is-a.dev">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=19&duration=3200&pause=900&color=23E5FF&center=true&vCenter=true&width=780&lines=Digital+twins+in+NVIDIA+Isaac+Sim%2C+with+real+firmware+in+the+loop;ROS+2+%C2%B7+Nav2+%C2%B7+ros2_control+%C2%B7+OpenUSD;From+URDF%2C+to+a+trained+policy%2C+to+real+hardware;Debugging+the+layers+in+between" alt="Digital twins in NVIDIA Isaac Sim, ROS 2, Nav2, ros2_control, OpenUSD" />
</a>

<p>
  <a href="https://www.pranavkolekar.is-a.dev"><img src="https://img.shields.io/badge/Portfolio-pranavkolekar.is--a.dev-23E5FF?style=for-the-badge&logo=vercel&logoColor=white&labelColor=0d1117" alt="Portfolio" /></a>
  <a href="https://linkedin.com/in/pranav-kolekar"><img src="https://img.shields.io/badge/LinkedIn-pranav--kolekar-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white&labelColor=0d1117" alt="LinkedIn" /></a>
  <a href="mailto:pranavkolekar13@gmail.com"><img src="https://img.shields.io/badge/Email-Get%20in%20touch-7CFF6B?style=for-the-badge&logo=gmail&logoColor=white&labelColor=0d1117" alt="Email" /></a>
  <a href="https://www.pranavkolekar.is-a.dev/CV_Pranav_Kolekar.pdf"><img src="https://img.shields.io/badge/CV-PDF-e8ecf5?style=for-the-badge&logo=readdotcv&logoColor=white&labelColor=0d1117" alt="CV" /></a>
</p>

<img src="https://img.shields.io/badge/Robotics%20Software%20Engineer-Neural%20Foundry-23E5FF?style=flat-square&labelColor=0d1117" alt="Current role" />
<img src="https://img.shields.io/badge/Based%20in-Hyderabad%2C%20India-7CFF6B?style=flat-square&labelColor=0d1117" alt="Location" />
<img src="https://komarev.com/ghpvc/?username=pranavk-2003&label=Profile%20views&color=23e5ff&style=flat-square" alt="Profile views" />

</div>

<br />

```yaml
# $ ros2 param dump /pranav
role:        Robotics Software Engineer @ Neural Foundry   # Feb 2026 – present
building:    Isaac Sim digital twins · firmware-in-the-loop · mobile manipulation
training:    Doosan A0509 + AG95 in Isaac Lab (PPO reach → lift → imitation → VLA)
shipping:    ROS 2 Jazzy · Nav2 · ros2_control · OpenUSD · Docker
open_to:     simulation, navigation and manipulation work on real robots
```

## 🦾 About

I build the software that gets robots from simulation onto the floor: **digital twins in NVIDIA Isaac Sim**, **ROS 2 navigation and manipulation stacks**, and the **robot-learning pipelines** that train policies and deploy them on hardware.

My favourite bugs are the ones hiding between layers: a USD joint that silently anchors to the world frame, a QoS profile that starves a camera stream, a LiDAR ray that turns the floor into an obstacle. I go after root causes and write them up.

<br />

## 📈 By the numbers

<table>
  <tr>
    <td align="center" width="33%"><h3>~10 m</h3><sub>stale world anchor found inside an Isaac Sim tool joint, an <b>NVIDIA-confirmed</b> Isaac Sim 5.1 defect</sub></td>
    <td align="center" width="33%"><h3>6 → 15 Hz</h3><sub>camera stream restored by fixing the topic's DDS QoS, not the camera</sub></td>
    <td align="center" width="33%"><h3>120 → 8 fps</h3><sub>Isaac Sim on L40S at 8 instances; isolated a ~4-core-per-instance CPU ceiling for infra sizing</sub></td>
  </tr>
  <tr>
    <td align="center"><h3>4.5 mm</h3><sub>mean reach error from a PPO policy on a 6-DOF Doosan A0509 in Isaac Lab</sub></td>
    <td align="center"><h3>50+</h3><sub>teleop demonstrations collected to train ACT and Diffusion Policy models that ran on hardware</sub></td>
    <td align="center"><h3>Merged</h3><sub>upstream fix for phantom floor collisions in Nav2's TurtleBot simulation</sub></td>
  </tr>
</table>

<br />

## 🛠️ Featured work

<table>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/pranavk-2003/ros2-assembly-autonomy">🔩 ros2-assembly-autonomy</a></h3>
      Recipe-driven robotic assembly with a simulated UR5e. Two JSON recipes change the parts and target poses while the same code plans, executes and verifies all 13 steps. Swappable motion planners, perception-failure handling that pauses for an operator, and a headless runner that tests the whole flow without ROS.
      <br /><br />
      <img src="https://img.shields.io/badge/ROS_2-Jazzy-22314E?style=flat-square&logo=ros&logoColor=white" alt="ROS 2" />
      <img src="https://img.shields.io/badge/MoveIt_2-cuRobo-23E5FF?style=flat-square&labelColor=0d1117" alt="MoveIt 2" />
      <img src="https://img.shields.io/badge/Gazebo-Pytest-F58113?style=flat-square&labelColor=0d1117" alt="Gazebo" />
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/pranavk-2003/Isaaclab">🤖 Doosan A0509 in Isaac Lab</a></h3>
      One arm and a two-finger gripper, from URDF to a trained and evaluated policy. Every phase has a measurable pass/fail gate: 20/20 grasps held, a 0.35 s joint-step settle, and 4.5 mm mean reach error. Next on the roadmap: lift with cameras, Isaac Lab Mimic, SmolVLA and GR00T, then the real robot.
      <br /><br />
      <img src="https://img.shields.io/badge/Isaac_Lab-2.3-76B900?style=flat-square&logo=nvidia&logoColor=white" alt="Isaac Lab" />
      <img src="https://img.shields.io/badge/Isaac_Sim-5.1-76B900?style=flat-square&logo=nvidia&logoColor=white" alt="Isaac Sim" />
      <img src="https://img.shields.io/badge/RL-PPO-7CFF6B?style=flat-square&labelColor=0d1117" alt="PPO" />
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/pranavk-2003/F1tenth">🏎️ F1TENTH autonomy stack</a></h3>
      ROS 2 racing platform with a ros2_control VESC interface, LiDAR, IMU and RealSense, SLAM Toolbox and Cartographer mapping, AMCL, and Nav2 with Regulated Pure Pursuit for Ackermann steering. At Nxtwave I also deployed the full Autoware stack on the car, with NDT localisation, lane keeping and pure pursuit (<a href="https://github.com/pranavk-2003/AutowareForF1tenth">AutowareForF1tenth</a>).
      <br /><br />
      <img src="https://img.shields.io/badge/Autoware-NDT-23E5FF?style=flat-square&labelColor=0d1117" alt="Autoware" />
      <img src="https://img.shields.io/badge/Nav2-RPP-22314E?style=flat-square&logo=ros&logoColor=white" alt="Nav2" />
      <img src="https://img.shields.io/badge/C%2B%2B-17-00599C?style=flat-square&logo=cplusplus&logoColor=white" alt="C++" />
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/pranavk-2003/nav2_pose_saver">📍 nav2_pose_saver</a></h3>
      A lightweight ROS 2 C++ node that keeps a robot's pose across restarts. It saves the pose periodically with atomic file swaps, so a power cut can't corrupt it, and services start, stop and trigger saves at runtime. Tested on ROS 2 Jazzy.
      <br /><br />
      <img src="https://img.shields.io/badge/ROS_2-Jazzy-22314E?style=flat-square&logo=ros&logoColor=white" alt="ROS 2" />
      <img src="https://img.shields.io/badge/Nav2-integrated-23E5FF?style=flat-square&labelColor=0d1117" alt="Nav2" />
      <img src="https://img.shields.io/badge/C%2B%2B-rclcpp-00599C?style=flat-square&logo=cplusplus&logoColor=white" alt="C++" />
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3><a href="https://github.com/pranavk-2003/RL">🧠 Sim-to-real RL on a MyCobot 280</a></h3>
      In progress: a SAC policy trained in a custom MuJoCo Gymnasium environment, to be deployed on the real arm through a ROS 2 lifecycle node. The plan covers domain randomisation, latency modelling and conservative safety clamps before the first hardware run.
      <br /><br />
      <img src="https://img.shields.io/badge/MuJoCo-SAC-7CFF6B?style=flat-square&labelColor=0d1117" alt="MuJoCo" />
      <img src="https://img.shields.io/badge/Python-SB3-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
    </td>
    <td width="50%" valign="top">
      <h3><a href="https://www.pranavkolekar.is-a.dev">🌐 This portfolio</a></h3>
      A scroll-driven 3D robotics lab built on WebGPU, with robot models converted from real URDFs. Below it, a 2D AMR plans with A* over a live costmap and steers around the page with pure pursuit and a simulated LiDAR.
      <br /><br />
      <img src="https://img.shields.io/badge/three.js-WebGPU-e8ecf5?style=flat-square&logo=threedotjs&logoColor=black" alt="three.js" />
      <img src="https://img.shields.io/badge/Next.js-15-0d1117?style=flat-square&logo=nextdotjs&logoColor=white" alt="Next.js" />
    </td>
  </tr>
</table>

<br />

## 🔬 Field notes

Debugging write-ups from real systems, each with a root cause and a measured result:

| | Case study | Result |
|---|---|---|
| 🧲 | [**The robot that flew off on spawn**](https://www.pranavkolekar.is-a.dev/work/isaac-sim-usd-fly-off): a suction joint with no `body1` baked a world anchor into the asset | NVIDIA-confirmed Isaac Sim 5.1 bug |
| 📷 | [**Camera stream under 6 Hz**](https://www.pranavkolekar.is-a.dev/work/camera-stream-qos): a Best Effort QoS profile dropping frames under load | **6 → 15 Hz** |
| 📐 | [**A gantry that missed its deadlines**](https://www.pranavkolekar.is-a.dev/work/gantry-goal-timing): asymmetric axes under ros2_control traced an L instead of a line | every setpoint in **one control period** |
| 🛰️ | [**Phantom floor collisions in Nav2**](https://www.pranavkolekar.is-a.dev/work/nav2-false-collisions): max-range LiDAR rays registering as obstacles | fixed and **merged upstream** |

<br />

## 💼 Experience

<table>
  <tr>
    <td width="30%" valign="top"><b>Neural Foundry</b><br /><sub>Robotics Software Engineer<br />Feb 2026 – present · Hyderabad</sub></td>
    <td valign="top">
      • Architected a <b>firmware-in-the-loop digital twin</b>: a C++/Python Isaac Sim extension that runs real device firmware for an 8-device lab-automation cell, entirely in the cloud<br />
      • Built a <b>mobile-manipulation twin</b> (differential-drive AMR + 6-DOF Doosan cobot) with ROS 2 / ros2_control and vision-guided pick-transport-place; tuned Nav2 across 5 subsystems<br />
      • Root-caused an <b>NVIDIA-confirmed Isaac Sim 5.1 defect</b> through OpenUSD layer inspection and shipped the team workaround<br />
      • Benchmarked multi-instance Isaac Sim on L40S GPUs and found the CPU ceiling that set infrastructure sizing
    </td>
  </tr>
  <tr>
    <td valign="top"><b>Nxtwave Disruptive Technologies</b><br /><sub>Robotics Software Engineer<br />Jun 2025 – Jan 2026 · Hyderabad</sub></td>
    <td valign="top">
      • Extended the <b>Unitree Go2</b> ROS 2 SDK with dual transport over WebRTC and CycloneDDS<br />
      • Built a <b>LeRobot</b> leader–follower teleop pipeline; trained <b>ACT</b> and <b>Diffusion Policy</b> models that ran repeatably on hardware<br />
      • Deployed the full <b>Autoware</b> stack on an F1TENTH vehicle<br />
      • Wrote a serial control stack for a bus-servo 6-DOF arm with DH-parameter forward kinematics
    </td>
  </tr>
  <tr>
    <td valign="top"><b>Ondroid</b><br /><sub>Robotics Developer · Contract<br />Feb 2025 – Jan 2026 · Finland (remote)</sub></td>
    <td valign="top">
      • Automated Python/OpenCV verification pipelines for a robotics assessment platform<br />
      • Integrated Pytest into the CI backend to keep releases free of regressions
    </td>
  </tr>
</table>

<details>
<summary><b>Earlier: Robocon lead, internships and embedded work</b></summary>
<br />

| Where | Role | When | What |
|---|---|---|---|
| M.E.S. Wadia College of Engineering | Robotics Lead, Robocon | Feb – Jul 2024 | Led a two-robot team at **ABU Robocon 2024, New Delhi**; full ROS 2 navigation stack with URDF, odometry, LiDAR, IMU and Gazebo |
| Canspirit AI | Electronics Intern | Mar – May 2024 | IoT sensor nodes and Python data-logging pipelines |
| Indkarta LLP | Embedded Systems Developer | Oct 2023 – Jan 2024 | KiCad PCBs and firmware for two embedded systems in clinical medication processing |

🎓 **B.E. Electronics & Telecommunications**, M.E.S. Wadia College of Engineering, Pune (2021 – 2025, First Class)

</details>

<br />

## 🧰 Tech stack

<sub>★ = what I use daily</sub>

<table>
  <tr>
    <td width="22%"><b>Languages</b></td>
    <td>
      <img src="https://img.shields.io/badge/★_Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
      <img src="https://img.shields.io/badge/★_C%2FC%2B%2B-00599C?style=for-the-badge&logo=cplusplus&logoColor=white" alt="C/C++" />
    </td>
  </tr>
  <tr>
    <td><b>Robotics</b></td>
    <td>
      <img src="https://img.shields.io/badge/★_ROS_2_Humble%2FJazzy-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="ROS 2" />
      <img src="https://img.shields.io/badge/★_Nav2-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="Nav2" />
      <img src="https://img.shields.io/badge/ros2__control-22314E?style=for-the-badge&logo=ros&logoColor=white" alt="ros2_control" />
      <img src="https://img.shields.io/badge/Autoware-0d1117?style=for-the-badge" alt="Autoware" />
      <img src="https://img.shields.io/badge/LeRobot-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black" alt="LeRobot" />
    </td>
  </tr>
  <tr>
    <td><b>Simulation</b></td>
    <td>
      <img src="https://img.shields.io/badge/★_NVIDIA_Isaac_Sim-76B900?style=for-the-badge&logo=nvidia&logoColor=white" alt="NVIDIA Isaac Sim" />
      <img src="https://img.shields.io/badge/★_OpenUSD-0d1117?style=for-the-badge" alt="OpenUSD" />
      <img src="https://img.shields.io/badge/Gazebo-F58113?style=for-the-badge&logo=gazebo&logoColor=white" alt="Gazebo" />
      <img src="https://img.shields.io/badge/URDF%2FSDF-22314E?style=for-the-badge" alt="URDF/SDF" />
    </td>
  </tr>
  <tr>
    <td><b>Perception</b></td>
    <td>
      <img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
      <img src="https://img.shields.io/badge/YOLO-111F68?style=for-the-badge" alt="YOLO" />
      <img src="https://img.shields.io/badge/AprilTag%20%2F%20ArUco-0d1117?style=for-the-badge" alt="AprilTag / ArUco" />
      <img src="https://img.shields.io/badge/LiDAR%20%2B%20IMU%20fusion-0d1117?style=for-the-badge" alt="Sensor fusion" />
    </td>
  </tr>
  <tr>
    <td><b>Robot learning</b></td>
    <td>
      <img src="https://img.shields.io/badge/ACT-7CFF6B?style=for-the-badge&labelColor=0d1117" alt="ACT" />
      <img src="https://img.shields.io/badge/Diffusion%20Policy-7CFF6B?style=for-the-badge&labelColor=0d1117" alt="Diffusion Policy" />
      <img src="https://img.shields.io/badge/CUDA-76B900?style=for-the-badge&logo=nvidia&logoColor=white" alt="CUDA" />
    </td>
  </tr>
  <tr>
    <td><b>Systems</b></td>
    <td>
      <img src="https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
      <img src="https://img.shields.io/badge/AWS-232F3E?style=for-the-badge" alt="AWS" />
      <img src="https://img.shields.io/badge/MQTT-660066?style=for-the-badge&logo=mqtt&logoColor=white" alt="MQTT" />
      <img src="https://img.shields.io/badge/Modbus%20TCP%20%2F%20PLC-0d1117?style=for-the-badge" alt="Modbus TCP / PLC" />
      <img src="https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="Pytest" />
      <img src="https://img.shields.io/badge/KiCad-314CB0?style=for-the-badge&logo=kicad&logoColor=white" alt="KiCad" />
    </td>
  </tr>
  <tr>
    <td><b>Hardware</b></td>
    <td>
      <img src="https://img.shields.io/badge/Doosan%20cobots-0d1117?style=for-the-badge" alt="Doosan cobots" />
      <img src="https://img.shields.io/badge/Unitree%20Go2-0d1117?style=for-the-badge" alt="Unitree Go2" />
      <img src="https://img.shields.io/badge/F1TENTH-0d1117?style=for-the-badge" alt="F1TENTH" />
      <img src="https://img.shields.io/badge/Bus%20servos-0d1117?style=for-the-badge" alt="Bus servos" />
    </td>
  </tr>
</table>

<br />

## 🤝 Collaborations

**Physicl Studio, closed beta.** Physicl invited me to test Physicl Studio during its closed beta and to give product feedback and feature suggestions. I assessed whether its synthetic data is usable for training and evaluating manipulation policies, rather than how good the scenes look. That meant checking the per-frame annotations, camera and object poses, and intrinsics, and reviewing how much control the user has during generation. [Watch on LinkedIn ↗](https://lnkd.in/p/dYypffRC)

<br />

## 📊 GitHub activity

<div align="center">
  <img height="165" src="https://github-readme-stats.vercel.app/api?username=pranavk-2003&show_icons=true&include_all_commits=true&count_private=true&hide_border=true&rank_icon=github&bg_color=0d1117&title_color=23e5ff&icon_color=7cff6b&text_color=c9d1d9" alt="GitHub stats" />
  <img height="165" src="https://streak-stats.demolab.com?user=pranavk-2003&hide_border=true&background=0d1117&ring=23e5ff&fire=7cff6b&currStreakNum=e8ecf5&sideNums=e8ecf5&currStreakLabel=23e5ff&sideLabels=9fb3c8&dates=6b7a8f&stroke=1f2937" alt="GitHub streak" />
  <br />
  <img height="165" src="https://github-readme-stats.vercel.app/api/top-langs/?username=pranavk-2003&layout=compact&langs_count=6&hide=makefile,cmake,powershell&hide_border=true&bg_color=0d1117&title_color=23e5ff&text_color=c9d1d9" alt="Top languages" />
</div>

<br />

## 📡 Let's talk

I'm glad to talk about simulation, digital twins, navigation, manipulation and robot learning, especially work that has to run on a real robot.

<div align="center">

<p>
  <a href="https://www.pranavkolekar.is-a.dev"><img src="https://img.shields.io/badge/Portfolio-pranavkolekar.is--a.dev-23E5FF?style=for-the-badge&logo=vercel&logoColor=white&labelColor=0d1117" alt="Portfolio" /></a>
  <a href="https://linkedin.com/in/pranav-kolekar"><img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white&labelColor=0d1117" alt="LinkedIn" /></a>
  <a href="mailto:pranavkolekar13@gmail.com"><img src="https://img.shields.io/badge/Email-pranavkolekar13%40gmail.com-7CFF6B?style=for-the-badge&logo=gmail&logoColor=white&labelColor=0d1117" alt="Email" /></a>
</p>

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:23e5ff,45:0b2e3a,100:05060a&height=130&section=footer&text=Sim%20it.%20Ship%20it.%20Measure%20it.&fontSize=26&fontColor=e8ecf5&fontAlignY=72" width="100%" alt="Sim it. Ship it. Measure it." />

</div>
