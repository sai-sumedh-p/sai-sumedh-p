"""Every word that appears in the drawings. Edit here, then run build.py."""

NAME = "Sai Sumedh P"
ROLE = "Robotics and automation engineering student"
TAGLINE = "I take machines from CAD and simulation to working hardware."

FACTS = [
    ("15% faster", "palletizing on a real", "6-axis robot cell"),
    ("0.207 mm", "tool center point error", "after calibration"),
    ("Top 2", "of 1,400+ teams at", "NitiQuest 2026"),
]

STRIP = [
    # label, value, shorter value for phones
    ("Based in", "Bangalore, India", "Bangalore, India"),
    ("Studying", "B.Tech Robotics, 2024–2028", "B.Tech, 2024–2028"),
    ("Open to", "Internships, worldwide", "Internships, worldwide"),
    ("Cycle time", "9.3 s, as on the real cell", "9.3 s, as on the real cell"),
]

CARDS = [
    # file, drawing, title, text, result, when
    ("robot-cell", "sorting", "Vision-guided robot cell",
     "A 6-axis industrial arm that palletizes, stacks and sorts parts by color and shape.", "15% faster, 0.207 mm error", "Sep 2026"),
    ("crop-vehicle", "sprayer", "Crop-spraying ground vehicle",
     "Built from the frame up, with a centrifugal sprayer designed from scratch.", "Working in 2 print iterations", "Jul 2026"),
    ("vla-arm", "instructed", "Vision-language-action arm",
     "A 3D-printed SO-ARM101 that turns camera images and instructions into actions.", "Final review, March 2027", "In progress"),
    ("obstacle-avoidance", "avoiding", "Dynamic obstacle avoidance",
     "A TurtleBot3 that learns to plan its own path while the obstacles keep moving.", "Deep reinforcement learning", "In progress"),
]

BUTTONS = [
    # file, label, icon, main button
    ("portfolio", "Open my portfolio", "arrow", True),
    ("resume", "Resume", "page", False),
    ("linkedin", "LinkedIn", "people", False),
    ("email", "Email me", "mail", False),
]
