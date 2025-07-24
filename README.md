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
### Main Features
    [ ] create pictures for each taxa and when click it iwll shoow the details, meaning it will show for example small map for the taxa selected, iwth all hte charts related to it and lal the benchmarks and the studies related to it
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
