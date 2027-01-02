"""Every word that appears in the drawings. Edit here, then run build.py."""

NAME = "Sai Sumedh P"
ROLE = "Robotics and automation engineering student"
TAGLINE = "I take machines from CAD and simulation to working hardware."

FACTS = [
    # figure, line one, line two
    ("Top 2", "of 1,400+ teams,", "NitiQuest 2026"),
    ("2nd place", "ICSRF 2025 Hackathon,", "INR 50,000 grant"),
    ("1st prize", "Amrita University", "Hackathon"),
]

STRIP = [
    # label, value, shorter value for phones
    ("Based in", "Bangalore, India", "Bangalore, India"),
    ("Studying", "B.Tech Robotics, 2024–2028", "B.Tech, 2024–2028"),
    ("Open to", "Internships, worldwide", "Internships, worldwide"),
    ("Cycle time", "9.3 s, as on the real cell", "9.3 s, as on the real cell"),
]

CARDS = [
    # file, photo or drawing, title, text, result, when
    ("ros2-website", "nodetorobot.jpg", "NodeToRobot",
     "A free website that teaches ROS 2 with real commands, robots and physics.", "Checked against the real ROS 2", "Dec 2026"),
    ("robot-cell", "sorting", "Vision-guided robot cell",
     "A 6-axis industrial arm that palletizes, stacks and sorts parts by color and shape.", "15% faster, 0.207 mm error", "Sep 2026"),
    ("crop-vehicle", "crop-vehicle.jpg", "Crop-spraying ground vehicle",
     "Built from the frame up, with a centrifugal sprayer designed from scratch.", "Working in 2 print iterations", "Jul 2026"),
    ("vla-arm", "vla-arm.jpg", "Vision-language-action arm",
     "A 3D-printed SO-ARM101 that turns camera images and instructions into actions.", "Final review, March 2027", "In progress"),
    ("obstacle-avoidance", "obstacle-avoidance.jpg", "Dynamic obstacle avoidance",
     "A TurtleBot3 that learns to plan its own path while the obstacles keep moving.", "Deep reinforcement learning", "In progress"),
    ("control-lab", "circling", "Robotics and control lab",
     "Kinematics, dynamics and control of 2- and 3-link arms in MATLAB and Simulink.", "Joints within 0.12 degrees", "2026"),
]

BUTTONS = [
    # file, label, icon, main button
    ("portfolio", "Open my portfolio", "arrow", True),
    ("resume", "Resume", "page", False),
    ("linkedin", "LinkedIn", "people", False),
    ("email", "Email me", "mail", False),
]

SKILLS_TITLE = "What I work with"
SKILLS = [
    # group, then (icon or None, name): the same list as on the portfolio
    ("Robotics", [("ros", "ROS 2"), ("opencv", "OpenCV"), (None, "Gazebo"), ("mitsubishi", "MELFA-BASIC"),
                  ("mitsubishi", "RT ToolBox3"), (None, "Kinematics and dynamics")]),
    ("Programming", [("python", "Python"), ("cplusplus", "C++"), ("c", "C"), ("numpy", "NumPy"), ("pandas", "pandas"),
                     ("scikitlearn", "scikit-learn"), ("git", "Git")]),
    ("Control", [(None, "MATLAB"), (None, "Simulink"), (None, "PID tuning"), (None, "Hydraulics"),
                 (None, "Electro-pneumatics"), (None, "CODESYS (learning)")]),
    ("Mechanical", [("autodesk", "Fusion 360"), ("autodesk", "AutoCAD"), (None, "MSC Adams"),
                    (None, "3D printing"), (None, "Design for manufacture")]),
    ("Embedded", [("arduino", "Arduino"), ("raspberrypi", "Raspberry Pi"), ("arm", "ARM Cortex-M"),
                  (None, "Motor drivers"), (None, "Sensor integration")]),
]
