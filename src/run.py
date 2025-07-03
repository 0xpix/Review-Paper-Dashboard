import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.app.app import app
from src.app.layout import layout
import src.app.components.map_callbacks
import src.app.components.legend_callbacks
import src.app.components.sidebar_callbacks

app.layout = layout

if __name__ == "__main__":
    app.run(debug=True)
