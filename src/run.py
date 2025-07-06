import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.app.app import app
from src.app.layout import layout
# Import callback modules to register them with the app
import src.app.components.map_callbacks  # noqa: F401
import src.app.components.legend_callbacks  # noqa: F401
import src.app.components.sidebar_callbacks  # noqa: F401
import src.app.components.benchmark_callbacks  # noqa: F401

app.layout = layout

if __name__ == "__main__":
    app.run(debug=True, port=8051)
