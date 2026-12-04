import sys
sys.path.insert(0, r"C:\Users\ABHISHEK\OneDrive\Documents\AI-Career-Councelor\AI-Personal-Career-Counselor\backend")
import main
print("main.__file__:", main.__file__)
print("All routes count:", len(main.app.routes))
for r in main.app.routes:
    print(" ", getattr(r, "methods", set()), getattr(r, "path", str(r)))
