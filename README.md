# MATHOIDS 🪐

A math arcade game built with Python. Destroy asteroids by solving math problems!

## How to Play
- Math problems fall from the sky as asteroids
- Type the answer and press Enter to destroy them
- Wrong answer = screen shake
- Miss an asteroid = lose a life
- You have 3 lives — don't let them reach the bottom!

## How to Run

1. Install Python from python.org
2. Install requirements:
   pip install pygame numpy
3. Run the game:
   python main.py

## Controls
- Type numbers to answer
- Enter = submit answer
- Backspace = delete
- R = restart after game over

## Files
- main.py → main game loop
- mathoid.py → asteroid logic
- hud.py → score and lives display
- particles.py → explosion effects
- parser.py → math expression solver
- sound_engine.py → sound effects

## Made with
- Python
- Pygame