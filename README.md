# Review-Paper-Dashboard

To run for the first time use:
```bash
make app
```

or:
```bash
make dashboard
```

## Todo List
### 🧠 Core Data Visualization & Exploration

* [ ] **Overview Dashboard**

  * [x] Summary cards: total studies, years, regions, algorithm types
  * [ ] Timeline: publication trends + quality score overlays
  * [ ] Distribution charts: ML algorithms, taxa, regions, data types

* [ ] **Interactive Study Browser**

  * [ ] Searchable & sortable study table
  * [ ] Expandable rows with detailed metadata and scores
  * [ ] Export functionality for filtered data

---

### 🧪 Quality Assessment Features

* [ ] **Quality Score Analytics**

  * [ ] Radar/spider charts for individual/group profiles
  * [ ] Heatmap of scores across criteria
  * [ ] Trends over time
  * [ ] Comparative quality by algorithm/region/taxa

* [ ] **Quality Benchmarking**

  * [ ] Rank studies by overall quality
  * [ ] Highlight top-performing "exemplar studies"
  * [ ] Gap analysis: underperformed quality criteria

---

### 🔍 Interactive Filtering & Exploration

* [x] **Multi-dimensional Filtering Panel**

  * [x] Algorithm type
  * [x] Method filters (ML Algorithm Specific)
  * [x] Taxa/species (hierarchical dropdown)
  * [x] Region filters (broad & specific)
  * [x] Year range slider
  * [x] Data availability & quality thresholds
  * [x] Dataset size filter
  * [x] Evaluation method filter
  * [x] Data representation filter
  * [x] Preprocessing methods filter

* [x] **Advanced Search**

  * [x] Full-text search (title, author, metadata)
  * [x] Boolean search support
  * [x] Saved filter presets
  * [x] Clear all filters functionality

---

## ✅ NEWLY IMPLEMENTED FEATURES

### 🧪 Benchmark Tab - Quality Assessment Features

The dashboard now includes a comprehensive **Benchmark tab** that provides advanced quality assessment and benchmarking capabilities for machine learning studies in bioacoustics.

#### Quality Score Analytics
- **Radar/Spider Charts**: Compare quality profiles of individual studies or study groups across multiple metrics (Accuracy, Precision, Recall, F1 Score, Specificity, UAR)
- **Quality Heatmap**: Visualize quality scores across studies and criteria with color-coded intensity
- **Trends Over Time**: Track quality metric evolution across publication years
- **Comparative Analysis**: Compare quality distributions across ML algorithm categories, regions, and taxa using box plots

#### Quality Benchmarking
- **Study Rankings**: Rank studies by overall quality score (normalized average of available metrics)
- **Exemplar Studies**: Identify top-performing studies with detailed metadata
- **Gap Analysis**: Analyze reporting completeness and identify underreported quality metrics

#### Available Quality Metrics
- **Accuracy**: Overall classification accuracy (~70% of studies report)
- **Precision**: Positive prediction accuracy (~36% of studies report)
- **Recall**: True positive rate/sensitivity (~36% of studies report)
- **F1 Score**: Harmonic mean of precision/recall (~64% of studies report)
- **Specificity**: True negative rate (~18% of studies report)
- **UAR**: Unweighted Average Recall (~9% of studies report)

#### Usage Workflow
1. Navigate to the **Benchmark** tab
2. Select analysis type: Analytics, Rankings, or Gap Analysis
3. Choose visualization type (Radar Chart, Heatmap, Trends, etc.)
4. Apply filters to focus on specific subsets (year, ML category, taxa)
5. For radar charts, select multiple studies to compare
6. Interpret results to identify patterns, best practices, and research gaps

### 🎯 Enhanced Interactive Filtering
The dashboard now includes comprehensive filtering capabilities:

#### **Basic Filters**
- **Year Selection**: Individual year or range slider (2020-2024)
- **ML Algorithm Categories**: Deep Learning, Traditional ML
- **ML Algorithm Methods**: 35+ specific methods (CNN, ResNet50, etc.)

#### **Geographic & Taxonomic Filters**
- **Taxa Orders**: 7 taxonomic orders with hierarchical species selection
- **Species**: Dynamic dropdown that updates based on selected taxa
- **Regions (Broad)**: 5 broad geographic regions
- **Regions (Specific)**: 14+ specific countries/locations

#### **Data Quality & Methodology Filters**
- **Quality Thresholds**: Sliders for performance metrics
  - Accuracy: 0.820 - 0.994
  - Precision: 0.557 - 1.000
  - Recall: 0.700 - 0.990
  - Specificity: 0.872 - 1.000
  - F1 Score: 0.648 - 0.990
  - UAR: 0.875 - 0.936

#### **Dataset Characteristics**
- **Dataset Size Filters**: Range sliders for train/validation/test splits
  - Training data: 79 - 139,388 samples
  - Validation data: 9 - 59,740 samples
  - Testing data: 38 - 25,920 samples
  - Total duration: 0.4 - 11,074 hours

#### **Methodology Filters**
- **Data Availability**: 3 availability categories
- **Evaluation Methods**: 3 evaluation approaches
- **Data Representations**: 5 representation types (Spectrogram, Mel-spectrogram, etc.)
- **Preprocessing Methods**: 8+ preprocessing techniques

### 🔍 Advanced Search Capabilities

#### **Full-Text Search**
- Search across titles, authors, focus areas, and significant findings
- Case-insensitive keyword matching
- Real-time filtering as you type

#### **Boolean Search**
- Support for logical operators: `AND`, `OR`, `NOT`
- Complex queries: `"CNN AND bird"` or `"detection NOT classification"`
- Quote support for exact phrase matching

#### **Filter Management**
- **Save Presets**: Save current filter combinations for later use
- **Load Presets**: Quickly apply saved filter configurations
- **Clear All**: Reset all filters to default state
- **Dynamic UI**: Filters appear/disappear based on selection

### 🗺️ Enhanced Map Visualization
- **Interactive Choropleth**: Click countries for detailed study information
- **Multi-filter Integration**: Map updates in real-time with all filter combinations
- **Hover Details**: Country-specific statistics and study previews
- **Legend Updates**: Dynamic legend showing filtered results

### 📊 Chart Integration
- **Tabbed Interface**: Switch between map view and charts
- **Filter Synchronization**: Charts respect all active filters
- **Multiple Chart Types**: Time trends, distributions, heatmaps
- **Export Ready**: High-resolution chart generation

## 🚀 Usage Instructions

### Getting Started
1. **Install Dependencies**: `pip install -r requirements.txt`
2. **Run Dashboard**: `python -m src.run` or `make dashboard`
3. **Open Browser**: Navigate to `http://localhost:8050`

### Using the Enhanced Filters

#### **Basic Filtering**
1. Select "Filters" tab in the sidebar
2. Choose "Select Additional Filters" to enable filter categories
3. Configure individual filters as they appear

#### **Advanced Search**
1. Use the "Full-Text Search" box for keyword searches
2. Try "Boolean Search" for complex queries
3. Save useful filter combinations with "Save Current Filters"

#### **Quality Analysis**
1. Enable "Quality Thresholds" in filters
2. Adjust sliders to focus on high-performing studies
3. Combine with other filters for targeted analysis

#### **Dataset Exploration**
1. Enable "Dataset Size" filters
2. Use sliders to find studies with specific data characteristics
3. Cross-reference with methodology filters

### Example Use Cases

#### **Finding High-Quality CNN Studies**
1. Set ML Category to "Deep Learning"
2. Set ML Methods to include "CNN"
3. Adjust quality thresholds (e.g., F1 Score > 0.9)
4. Save as preset: "High-Quality CNN Studies"

#### **Regional Analysis**
1. Filter by specific regions or countries
2. Compare ML approaches across geographic areas
3. Analyze taxa distribution by region

#### **Methodology Comparison**
1. Filter by data representation type
2. Compare preprocessing approaches
3. Analyze performance across different evaluation methods

## 📈 Data Overview
- **Total Studies**: 33 entries
- **Unique Papers**: 24 research papers
- **Geographic Coverage**: 28 countries with study data
- **Temporal Span**: 2020-2024
- **Taxonomic Diversity**: 7 taxa orders represented
- **ML Approaches**: 2 main categories, 35+ specific methods

---
### 🧪 Quality Assessment Features

* [x] **Quality Score Analytics**

  * [x] Radar/spider charts for individual/group profiles
  * [x] Heatmap of scores across criteria
  * [x] Trends over time
  * [x] Comparative quality by algorithm/region/taxa

* [x] **Quality Benchmarking**

  * [x] Rank studies by overall quality
  * [x] Highlight top-performing "exemplar studies"
  * [x] Gap analysis: underperformed quality criteriax


### 🌍 Geospatial Visualization

* [ ] **Interactive World Map**

  * [x] Study locations with customizable markers
  * [ ] Color-coding by algorithm/taxa/score/year
  * [ ] Clustering & zooming
  * [x] Hover/click for regional stats
  * [ ] Heatmap overlay for research density

---

### 📈 Performance & Methodology Analysis

* [ ] **Algorithm Performance**

  * [ ] Box/violin plots for accuracy, F1, etc.
  * [ ] Scatter plots: dataset size vs performance
  * [ ] Performance trends by algorithm

* [ ] **Methodology Patterns**

  * [ ] Sankey diagrams: pipeline flows
  * [ ] Co-occurrence plots: preprocessing & algorithms
  * [ ] Taxa/region-wise data representation preferences

---

### 📂 Data Availability & Reproducibility

* [ ] Reproducibility categorization (data/code availability)
* [ ] Interactive reproducibility checklist
* [ ] Visualize reproducibility gaps by study traits

---

### 📊 Dataset Characteristics Analysis

* [ ] Distribution of dataset sizes (train/val/test)
* [ ] Audio duration vs quality
* [ ] Data balance visualizations

---

### 🧩 Comparative Analysis Tools

* [ ] Side-by-side study comparisons
* [ ] Detailed quality & methodology breakdowns

---

### 🕰️ Temporal Analysis

* [ ] Timeline: quality score evolution
* [ ] Method adoption over time
* [ ] Geographic research expansion visualization

---

### 📤 Export & Reporting

* [ ] Auto-generated reports for filtered results
* [ ] Export charts (high-res)
* [ ] Export filtered data (CSV/JSON)
* [ ] Export study citations

---

### 💡 User Experience Enhancements

* [ ] Guided tutorials & onboarding
* [ ] Preset filters (e.g. "high quality", "rare taxa")
* [ ] Explanation of quality scoring system
* [ ] Responsive/mobile support
* [ ] Accessibility (WCAG compliance)

---

### 📊 Advanced Analytics (Optional)

* [ ] Correlation matrices (quality vs study traits)
* [ ] Significance testing for observed trends
* [ ] Predictive modeling: quality from metadata
* [ ] Research gap detection via clustering
