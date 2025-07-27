import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.app.app import app
# Import callback modules to register them with the app
import src.app.components.vizualization_tab_components.map_callbacks  # noqa: F401
import src.app.components.vizualization_tab_components.legend_callbacks  # noqa: F401
import src.app.components.vizualization_tab_components.sidebar_callbacks  # noqa: F401
import src.app.components.vizualization_tab_components.benchmark_callbacks  # noqa: F401

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))  # use PORT if set
    app.run_server(host="0.0.0.0", port=port, debug=True)
