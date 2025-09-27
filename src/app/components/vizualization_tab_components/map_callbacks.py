import plotly.graph_objects as go
from dash import Input, Output, State, html, dcc, callback_context
import pandas as pd
from src.app.app import app
from src.app.components.data.data_processing import get_data_processor, get_processed_data, get_filter_options, get_geojson_data, get_gdf

@app.callback(
    Output("conditional-dropdowns", "children"),
    Input("variables-dropdown", "value")
)
def show_variable_dropdowns(variables_selected):
    if not variables_selected:
        return []

    children = []

    if "ml_categories" in variables_selected:
        children.append(html.Div([
            html.Label("Select ML Category:", className="sidebar-label"),
            dcc.Dropdown(
                id="ml-category-dropdown",
                options=get_filter_options()['ml_category_options'],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "ml_methods" in variables_selected:
        children.append(html.Div([
            html.Label("Select ML Methods:", className="sidebar-label"),
            dcc.Dropdown(
                id="ml-methods-dropdown",
                options=get_filter_options()['ml_specific_options'],  # type: ignore
                value=["all"],
                multi=True,
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "year_range" in variables_selected:
        children.append(html.Div([
            html.Label("Select Year Range:", className="sidebar-label"),
            dcc.RangeSlider(
                id="year-range-slider",
                min=get_processed_data()['Year'].min(),
                max=get_processed_data()['Year'].max(),
                value=[get_processed_data()['Year'].min(), get_processed_data()['Year'].max()],
                marks=get_filter_options()['year_marks'],  # type: ignore
                step=1,
                tooltip={"placement": "bottom", "always_visible": True}
            ),
            html.Br(className="sidebar-br")
        ]))

    if "region_broad" in variables_selected:
        children.append(html.Div([
            html.Label("Select Region (Broad):", className="sidebar-label"),
            dcc.Dropdown(
                id="region-broad-dropdown",
                options=get_filter_options()['region_broad_options'],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "region_specific" in variables_selected:
        children.append(html.Div([
            html.Label("Select Region (Specific):", className="sidebar-label"),
            dcc.Dropdown(
                id="region-specific-dropdown",
                options=get_filter_options()['region_specific_options'],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "taxa" in variables_selected:
        children.append(html.Div([
            html.Label("Select Taxa:", className="sidebar-label"),
            dcc.Dropdown(
                id="taxa-dropdown",
                options=get_filter_options()['taxa_options'],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "species" in variables_selected:
        children.append(html.Div([
            html.Label("Select Species:", className="sidebar-label"),
            dcc.Dropdown(
                id="species-dropdown",
                options=[{"label": "All Species", "value": "all"}],
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "data_availability" in variables_selected:
        children.append(html.Div([
            html.Label("Select Data Availability:", className="sidebar-label"),
            dcc.Dropdown(
                id="data-availability-dropdown",
                options=get_filter_options()['data_availability_options'],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "quality_thresholds" in variables_selected:
        quality_components = []
        for metric, ranges in get_filter_options()['metric_ranges'].items():
            quality_components.extend([
                html.Label(f"{metric} Threshold:", className="sidebar-label"),
                dcc.RangeSlider(
                    id=f"{metric.lower().replace(' ', '-')}-threshold",
                    min=ranges['min'],
                    max=ranges['max'],
                    value=[ranges['min'], ranges['max']],
                    step=ranges['step'],
                    marks={ranges['min']: f"{ranges['min']:.2f}", ranges['max']: f"{ranges['max']:.2f}"},
                    tooltip={"placement": "bottom", "always_visible": True}
                ),
                html.Br(className="sidebar-br")
            ])
        children.append(html.Div(quality_components))

    if "dataset_size" in variables_selected:
        dataset_components = []
        for col, ranges in get_filter_options()['dataset_ranges'].items():
            dataset_components.extend([
                html.Label(f"{col}:", className="sidebar-label"),
                dcc.RangeSlider(
                    id=f"{col.lower().replace(' ', '-')}-slider",
                    min=ranges['min'],
                    max=ranges['max'],
                    value=[ranges['min'], ranges['max']],
                    step=ranges['step'],
                    marks={ranges['min']: f"{ranges['min']:.0f}", ranges['max']: f"{ranges['max']:.0f}"},
                    tooltip={"placement": "bottom", "always_visible": True}
                ),
                html.Br(className="sidebar-br")
            ])
        children.append(html.Div(dataset_components))

    if "evaluation_method" in variables_selected:
        children.append(html.Div([
            html.Label("Select Evaluation Method:", className="sidebar-label"),
            dcc.Dropdown(
                id="evaluation-method-dropdown",
                options=get_filter_options()['evaluation_method_options'],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "data_representation" in variables_selected:
        children.append(html.Div([
            html.Label("Select Data Representation:", className="sidebar-label"),
            dcc.Dropdown(
                id="data-representation-dropdown",
                options=get_filter_options()['data_representation_options'],  # type: ignore
                value="all",
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    if "preprocessing_methods" in variables_selected:
        children.append(html.Div([
            html.Label("Select Preprocessing Methods:", className="sidebar-label"),
            dcc.Dropdown(
                id="preprocessing-methods-dropdown",
                options=get_filter_options()['preprocessing_options'],  # type: ignore
                value=["all"],
                multi=True,
                clearable=False
            ),
            html.Br(className="sidebar-br")
        ]))

    return children


# Callback to update filter store when main dropdowns change
@app.callback(
    Output("filter-store", "data"),
    [
        Input("year-dropdown", "value"),
        Input("variables-dropdown", "value"),
        Input("search-input", "value"),
        Input("boolean-search-input", "value")
    ],
    [
        State("filter-store", "data")
    ]
)
def update_filter_store_main(year_value, variables_selected, search_text, boolean_search, current_store):
    """Update the filter store when main dropdowns change"""
    # Start with current store data or defaults
    new_store = current_store.copy() if current_store else {
        "year": "all",
        "ml_category": "all",
        "ml_methods": ["all"],
        "year_range": [get_processed_data()['Year'].min(), get_processed_data()['Year'].max()],
        "region_broad": "all",
        "region_specific": "all",
        "taxa": "all",
        "species": "all",
        "data_availability": "all",
        "evaluation_method": "all",
        "data_representation": "all",
        "preprocessing_methods": ["all"],
        "search_text": "",
        "boolean_search": "",
        **{f"{metric.lower().replace(' ', '_')}_threshold": [get_filter_options()['metric_ranges'][metric]['min'], get_filter_options()['metric_ranges'][metric]['max']]
           for metric in get_filter_options()['metric_ranges'].keys()},
        **{f"{col.lower().replace(' ', '_')}_range": [get_filter_options()['dataset_ranges'][col]['min'], get_filter_options()['dataset_ranges'][col]['max']]
           for col in get_filter_options()['dataset_ranges'].keys()}
    }

    # Update year (always available)
    new_store["year"] = year_value if year_value is not None else "all"

    # Update search terms
    new_store["search_text"] = search_text or ""
    new_store["boolean_search"] = boolean_search or ""

    # Reset other filters if they're not selected in variables dropdown
    if not variables_selected or "ml_categories" not in variables_selected:
        new_store["ml_category"] = "all"
    if not variables_selected or "ml_methods" not in variables_selected:
        new_store["ml_methods"] = ["all"]
    if not variables_selected or "year_range" not in variables_selected:
        new_store["year_range"] = [get_processed_data()['Year'].min(), get_processed_data()['Year'].max()]
    if not variables_selected or "region_broad" not in variables_selected:
        new_store["region_broad"] = "all"
    if not variables_selected or "region_specific" not in variables_selected:
        new_store["region_specific"] = "all"
    if not variables_selected or "taxa" not in variables_selected:
        new_store["taxa"] = "all"
    if not variables_selected or "species" not in variables_selected:
        new_store["species"] = "all"
    if not variables_selected or "data_availability" not in variables_selected:
        new_store["data_availability"] = "all"
    if not variables_selected or "evaluation_method" not in variables_selected:
        new_store["evaluation_method"] = "all"
    if not variables_selected or "data_representation" not in variables_selected:
        new_store["data_representation"] = "all"
    if not variables_selected or "preprocessing_methods" not in variables_selected:
        new_store["preprocessing_methods"] = ["all"]

    return new_store


# Separate callbacks for dynamic dropdowns
@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("ml-category-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_ml_category_filter(value, current_store):
    """Update ML category filter"""
    new_store = current_store.copy() if current_store else {"year": "all", "ml_category": "all", "region": "all", "taxa": "all"}
    new_store["ml_category"] = value if value is not None else "all"
    return new_store


@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("region-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_region_filter(value, current_store):
    """Update region filter"""
    new_store = current_store.copy() if current_store else {"year": "all", "ml_category": "all", "region": "all", "taxa": "all"}
    new_store["region"] = value if value is not None else "all"
    return new_store


@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("taxa-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_taxa_filter(value, current_store):
    """Update taxa filter"""
    new_store = current_store.copy() if current_store else {
        "year": "all", "ml_category": "all", "region_broad": "all", "taxa": "all",
        "ml_methods": ["all"], "year_range": [get_processed_data()['Year'].min(), get_processed_data()['Year'].max()],
        "region_specific": "all", "species": "all", "data_availability": "all",
        "evaluation_method": "all", "data_representation": "all",
        "preprocessing_methods": ["all"], "search_text": "", "boolean_search": ""
    }
    new_store["taxa"] = value if value is not None else "all"
    return new_store

# Additional callbacks for new filters
@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("ml-methods-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_ml_methods_filter(value, current_store):
    """Update ML methods filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["ml_methods"] = value if value is not None else ["all"]
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("year-range-slider", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_year_range_filter(value, current_store):
    """Update year range filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["year_range"] = value if value is not None else [get_processed_data()['Year'].min(), get_processed_data()['Year'].max()]
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("region-broad-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_region_broad_filter(value, current_store):
    """Update region broad filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["region_broad"] = value if value is not None else "all"
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("region-specific-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_region_specific_filter(value, current_store):
    """Update region specific filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["region_specific"] = value if value is not None else "all"
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("species-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_species_filter(value, current_store):
    """Update species filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["species"] = value if value is not None else "all"
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("data-availability-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_data_availability_filter(value, current_store):
    """Update data availability filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["data_availability"] = value if value is not None else "all"
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("evaluation-method-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_evaluation_method_filter(value, current_store):
    """Update evaluation method filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["evaluation_method"] = value if value is not None else "all"
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("data-representation-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_data_representation_filter(value, current_store):
    """Update data representation filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["data_representation"] = value if value is not None else "all"
    return new_store

@app.callback(
    Output("filter-store", "data", allow_duplicate=True),
    [Input("preprocessing-methods-dropdown", "value")],
    [State("filter-store", "data")],
    prevent_initial_call=True
)
def update_preprocessing_methods_filter(value, current_store):
    """Update preprocessing methods filter"""
    new_store = current_store.copy() if current_store else {}
    new_store["preprocessing_methods"] = value if value is not None else ["all"]
    return new_store

# Callbacks for quality threshold sliders
for metric in get_filter_options()['metric_ranges'].keys():
    metric_id = metric.lower().replace(' ', '-')

    @app.callback(
        Output("filter-store", "data", allow_duplicate=True),
        [Input(f"{metric_id}-threshold", "value")],
        [State("filter-store", "data")],
        prevent_initial_call=True
    )
    def update_quality_threshold_filter(value, current_store, metric=metric):
        """Update quality threshold filter"""
        new_store = current_store.copy() if current_store else {}
        threshold_key = f"{metric.lower().replace(' ', '_')}_threshold"
        filter_options = get_filter_options()
        new_store[threshold_key] = value if value is not None else [filter_options['metric_ranges'][metric]['min'], filter_options['metric_ranges'][metric]['max']]
        return new_store

# Callbacks for dataset size sliders
for col in get_filter_options()['dataset_ranges'].keys():
    col_id = col.lower().replace(' ', '-')

    @app.callback(
        Output("filter-store", "data", allow_duplicate=True),
        [Input(f"{col_id}-slider", "value")],
        [State("filter-store", "data")],
        prevent_initial_call=True
    )
    def update_dataset_size_filter(value, current_store, col=col):
        """Update dataset size filter"""
        new_store = current_store.copy() if current_store else {}
        range_key = f"{col.lower().replace(' ', '_')}_range"
        filter_options = get_filter_options()
        new_store[range_key] = value if value is not None else [filter_options['dataset_ranges'][col]['min'], filter_options['dataset_ranges'][col]['max']]
        return new_store

# Callback to update species dropdown based on taxa selection
@app.callback(
    Output("species-dropdown", "options"),
    [Input("taxa-dropdown", "value")],
    prevent_initial_call=True
)
def update_species_options(selected_taxa):
    """Update species options based on selected taxa"""
    if selected_taxa == "all" or not selected_taxa:
        return [{"label": "All Species", "value": "all"}]

    filter_options = get_filter_options()
    if selected_taxa in filter_options['species_by_taxa']:
        return filter_options['species_by_taxa'][selected_taxa]
    else:
        return [{"label": "All Species", "value": "all"}]

def filter_data(filter_store):
    """Filter data based on all selected filters"""
    filtered_data = get_processed_data().copy()

    # Filter by year
    if filter_store.get("year") != "all":
        filtered_data = filtered_data[filtered_data["Year"] == filter_store.get("year")]

    # Filter by year range
    if "year_range" in filter_store and filter_store["year_range"]:
        year_min_filter, year_max_filter = filter_store["year_range"]
        filtered_data = filtered_data[
            (filtered_data["Year"] >= year_min_filter) &
            (filtered_data["Year"] <= year_max_filter)
        ]

    # Filter by ML category
    if filter_store.get("ml_category") and filter_store.get("ml_category") != "all":
        filtered_data = filtered_data[filtered_data["ML Algorithm Category"] == filter_store.get("ml_category")]

    # Filter by ML methods
    if filter_store.get("ml_methods") and "all" not in filter_store.get("ml_methods", []):
        methods = filter_store.get("ml_methods", [])
        mask = pd.Series([False] * len(filtered_data))
        for method in methods:
            mask |= filtered_data["ML Algorithm Specific"].str.contains(method, case=False, na=False)  # type: ignore
        filtered_data = filtered_data[mask]

    # Filter by region broad
    if filter_store.get("region_broad") and filter_store.get("region_broad") != "all":
        filtered_data = filtered_data[filtered_data["Region Broad"] == filter_store.get("region_broad")]

    # Filter by region specific
    if filter_store.get("region_specific") and filter_store.get("region_specific") != "all":
        filtered_data = filtered_data[filtered_data["Region Specific"] == filter_store.get("region_specific")]

    # Filter by taxa
    if filter_store.get("taxa") and filter_store.get("taxa") != "all":
        filtered_data = filtered_data[filtered_data["Taxa Order List"] == filter_store.get("taxa")]

    # Filter by species
    if filter_store.get("species") and filter_store.get("species") != "all":
        filtered_data = filtered_data[filtered_data["Species"] == filter_store.get("species")]

    # Filter by data availability
    if filter_store.get("data_availability") and filter_store.get("data_availability") != "all":
        filtered_data = filtered_data[filtered_data["Data Availability"] == filter_store.get("data_availability")]

    # Filter by evaluation method
    if filter_store.get("evaluation_method") and filter_store.get("evaluation_method") != "all":
        filtered_data = filtered_data[filtered_data["Evaluation Method"] == filter_store.get("evaluation_method")]

    # Filter by data representation
    if filter_store.get("data_representation") and filter_store.get("data_representation") != "all":
        filtered_data = filtered_data[filtered_data["Data Representation"] == filter_store.get("data_representation")]

    # Filter by preprocessing methods
    if filter_store.get("preprocessing_methods") and "all" not in filter_store.get("preprocessing_methods", []):
        methods = filter_store.get("preprocessing_methods", [])
        mask = pd.Series([False] * len(filtered_data))
        for method in methods:
            mask |= filtered_data["Preprocessing Methods"].str.contains(method, case=False, na=False)  # type: ignore
        filtered_data = filtered_data[mask]

    # Filter by quality thresholds
    for metric in get_filter_options()['metric_ranges']:
        threshold_key = f"{metric.lower().replace(' ', '_')}_threshold"
        if threshold_key in filter_store and metric in filtered_data.columns:
            min_val, max_val = filter_store[threshold_key]
            metric_data = pd.to_numeric(filtered_data[metric], errors='coerce')
            filtered_data = filtered_data[
                (metric_data >= min_val) & (metric_data <= max_val) | metric_data.isna()
            ]

    # Filter by dataset sizes
    for col in get_filter_options()['dataset_ranges'].keys():
        range_key = f"{col.lower().replace(' ', '_')}_range"
        if range_key in filter_store and col in filtered_data.columns:
            min_val, max_val = filter_store[range_key]
            col_data = pd.to_numeric(filtered_data[col], errors='coerce')
            filtered_data = filtered_data[
                (col_data >= min_val) & (col_data <= max_val) | col_data.isna()  # type: ignore
            ]

    # Apply text search
    search_text = filter_store.get("search_text", "")
    boolean_search = filter_store.get("boolean_search", "")

    if search_text:
        search_columns = ['Title', 'Authors', 'Focus', 'Significant Findings']
        mask = pd.Series([False] * len(filtered_data))
        for col in search_columns:
            if col in filtered_data.columns:
                mask |= filtered_data[col].str.contains(search_text, case=False, na=False)  # type: ignore
        filtered_data = filtered_data[mask]

    if boolean_search:
        filtered_data = apply_boolean_search(filtered_data, boolean_search)

    return filtered_data

def apply_boolean_search(data, search_query):
    """Apply boolean search logic to the data"""
    import re

    # Simple boolean search implementation
    search_columns = ['Title', 'Authors', 'Focus', 'Significant Findings']

    # Replace AND, OR, NOT with & | ~
    query = search_query.upper()
    query = re.sub(r'\bAND\b', '&', query)
    query = re.sub(r'\bOR\b', '|', query)
    query = re.sub(r'\bNOT\b', '~', query)

    # Split by operators and extract terms
    terms = re.findall(r"'([^']*)'|\"([^\"]*)\"|(\S+)", query)
    terms = [term[0] or term[1] or term[2] for term in terms if term[0] or term[1] or term[2]]
    terms = [term for term in terms if term not in ['&', '|', '~']]

    # For simplicity, perform OR search on all terms
    if terms:
        mask = pd.Series([False] * len(data))
        for term in terms:
            if term.startswith('~'):
                # NOT logic
                term = term[1:]
                for col in search_columns:
                    if col in data.columns:
                        mask &= ~data[col].str.contains(term, case=False, na=False)
            else:
                # AND/OR logic
                for col in search_columns:
                    if col in data.columns:
                        mask |= data[col].str.contains(term, case=False, na=False)
        return data[mask]

    return data


# Preset management store (in-memory for now)
preset_store = {}

# Callbacks for preset management
@app.callback(
    [Output("preset-dropdown", "options"),
     Output("filter-store", "data", allow_duplicate=True)],
    [Input("save-preset-btn", "n_clicks"),
     Input("preset-dropdown", "value"),
     Input("clear-filters-btn", "n_clicks")],
    [State("filter-store", "data"),
     State("preset-dropdown", "options")],
    prevent_initial_call=True
)
def manage_presets(save_clicks, selected_preset, clear_clicks, current_filters, current_options):
    """Handle preset saving, loading, and clearing filters"""
    ctx = callback_context

    if not ctx.triggered:
        return current_options, current_filters

    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]

    if trigger_id == "save-preset-btn" and save_clicks:
        # Save current filters as a preset
        preset_name = f"Preset {len(preset_store) + 1}"
        preset_store[preset_name] = current_filters.copy()

        # Update options
        new_options = [{"label": name, "value": name} for name in preset_store.keys()]
        return new_options, current_filters

    elif trigger_id == "preset-dropdown" and selected_preset:
        # Load selected preset
        if selected_preset in preset_store:
            return current_options, preset_store[selected_preset]
        else:
            return current_options, current_filters

    elif trigger_id == "clear-filters-btn" and clear_clicks:
        # Clear all filters
        filter_options = get_filter_options()
        default_filters = {
            "year": "all",
            "ml_category": "all",
            "ml_methods": ["all"],
            "year_range": [filter_options['year_range'].min(), filter_options['year_range'].max()] if 'year_range' in filter_options else [get_processed_data()['Year'].min(), get_processed_data()['Year'].max()],
            "region_broad": "all",
            "region_specific": "all",
            "taxa": "all",
            "species": "all",
            "data_availability": "all",
            "evaluation_method": "all",
            "data_representation": "all",
            "preprocessing_methods": ["all"],
            "search_text": "",
            "boolean_search": "",
            **{f"{metric.lower().replace(' ', '_')}_threshold": [filter_options['metric_ranges'][metric]['min'], filter_options['metric_ranges'][metric]['max']]
               for metric in filter_options['metric_ranges'].keys()},
            **{f"{col.lower().replace(' ', '_')}_range": [filter_options['dataset_ranges'][col]['min'], filter_options['dataset_ranges'][col]['max']]
               for col in filter_options['dataset_ranges'].keys()}
        }
        return current_options, default_filters

    return current_options, current_filters


def aggregate_country_data(filtered_data):
    """Aggregate study counts by country"""
    if filtered_data.empty:
        return pd.DataFrame()

    # Count studies per country
    country_counts = filtered_data.groupby('Country').agg({
        'id': 'count',  # Count number of studies
        'Year': lambda x: list(x.unique()),  # List of years
        'ML Algorithm Category': lambda x: list(x.unique()),  # List of ML categories
    }).reset_index()

    country_counts = country_counts.rename(columns={'id': 'study_count'})

    # Merge with country geodata
    base_gdf = get_gdf()
    merged_data = base_gdf.merge(
        country_counts,
        left_on='NAME',
        right_on='Country',
        how='left'
    )

    # Fill NaN values
    merged_data['study_count'] = merged_data['study_count'].fillna(0).astype(int)
    merged_data['Year'] = merged_data['Year'].fillna('').astype(str)
    merged_data['ML Algorithm Category'] = merged_data['ML Algorithm Category'].fillna('').astype(str)

    return merged_data


@app.callback(
    Output("choropleth-map-loading", "children"),
    [Input("filter-store", "data")]
)
def update_map(filter_data_store):
    """Update map based on all selected filters"""
    # Filter data using comprehensive filter function
    filtered_data = filter_data(filter_data_store)

    # Aggregate country data
    country_data = aggregate_country_data(filtered_data)

    # Create the map figure
    fig = go.Figure()

    # Base layer (all countries in light gray)
    base_gdf = get_gdf()
    fig.add_trace(
        go.Choroplethmapbox(
            geojson=get_geojson_data(),
            locations=base_gdf["NAME"],
            z=[0] * len(base_gdf),
            colorscale=[[0, "rgba(220,220,220,0.3)"], [1, "rgba(220,220,220,0.3)"]],
            featureidkey="properties.NAME",
            showscale=False,
            hoverinfo="none",
            name="Countries"
        )
    )

    # Data layer (countries with studies)
    if not country_data.empty and country_data['study_count'].max() > 0:
        # Filter to only countries with studies
        countries_with_data = country_data[country_data['study_count'] > 0]

        if not countries_with_data.empty:
            # Create custom hover text
            hover_text = []
            for idx, row in countries_with_data.iterrows():
                text = f"<b>{row['NAME']}</b><br>"
                text += f"Studies: {row['study_count']}<br>"

                # Add years if available
                try:
                    years = eval(str(row['Year'])) if str(row['Year']) not in ['', 'nan', 'None'] else []
                except:
                    years = []
                if years:
                    text += f"Years: {', '.join(map(str, sorted(set(years))))}<br>"

                # Add ML categories if available
                try:
                    ml_cats = eval(str(row['ML Algorithm Category'])) if str(row['ML Algorithm Category']) not in ['', 'nan', 'None'] else []
                except:
                    ml_cats = []
                if ml_cats:
                    unique_cats = list(set(ml_cats))
                    text += f"ML Categories: {', '.join(unique_cats)}"

                hover_text.append(text)

            fig.add_trace(
                go.Choroplethmapbox(
                    geojson=get_geojson_data(),
                    locations=countries_with_data["NAME"],
                    z=countries_with_data["study_count"],
                    colorscale="Viridis",
                    zmin=0,
                    zmax=countries_with_data["study_count"].max(),
                    featureidkey="properties.NAME",
                    showscale=True,
                    colorbar=dict(
                        title="Number of Studies",
                        x=0.02,
                        xanchor="left",
                        thickness=15,
                        len=0.7,
                        bgcolor="rgba(255,255,255,0.8)",
                        bordercolor="rgba(0,0,0,0.2)",
                        borderwidth=1,
                    ),
                    hovertemplate='%{hovertext}<extra></extra>',
                    hovertext=hover_text,
                    name="Studies"
                )
            )

    # Update layout
    fig.update_layout(
        mapbox=dict(
            style="open-street-map",
            zoom=2,
            center={"lat": 20, "lon": 0}
        ),
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        height=600,
        uirevision="constant",  # Maintains zoom/pan state
    )

    from dash import dcc
    return dcc.Loading(
        id="choropleth-map-loading-inner",
        type="circle",
        children=[dcc.Graph(figure=fig, id="choropleth-map")]
    )
