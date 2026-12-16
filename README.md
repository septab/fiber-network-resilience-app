# Fiber Network Resilience
### GeoBIM Decision Support Tool

**Kista, Stockholm | Case Study 01**
[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://fiber-network-resilience.streamlit.app/)

## Live Application

[Launch the interactive GeoBIM application](https://fiber-network-resilience.streamlit.app/)

Explore routing scenarios, compare performance indicators and investigate the proposed crossing through an interactive map. No installation required.

An interactive GIS-based decision support tool for conceptual fiber network planning and early-stage infrastructure design.

## Project Objective

Explore how spatial analysis can support infrastructure planning by identifying alternative routes, potential shared vulnerabilities and network optimization opportunities.

## Methodology

- Spatial network preparation and topology analysis
- Shortest path analysis
- Penalty-based alternative routing
- Shared route analysis
- Network optimization through a proposed crossing
- Interactive scenario comparison

## Key Results

| Indicator | Original | Optimized |
|---|---:|---:|
| Alternative route length | 2,974.00 m | 2,385.33 m |
| Shared route length | 198.44 m | 198.44 m |
| Shared route proportion | 6.67% | 8.32% |
| Length reduction | 0% | 19.79% |

A proposed 9.6-meter crossing resulted in a potential route length reduction of approximately 589 meters.

The analysis demonstrates that improved routing efficiency does not necessarily imply improved physical resilience.

## Interactive Application

The application supports:

- Routing scenario selection
- Interactive spatial visualization
- Comparative performance indicators
- Proposed crossing visualization
- Preliminary engineering assessment

## Technology Stack

- QGIS
- GRASS GIS
- Python
- GeoPandas
- Streamlit
- Folium
- Plotly
- GeoPackage
- SWEREF 99 TM (EPSG:3006)

## Local Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Limitations and Data Sources

This is a conceptual study using road network data as a proxy for potential fiber routes. It does not represent existing fiber infrastructure.

Physical feasibility, underground utility conflicts and actual network resilience require further engineering investigation.

Spatial data: © OpenStreetMap contributors.  
https://www.openstreetmap.org/copyright

## Future Development

- Conceptual BIM crossing design
- GIS–BIM spatial coordination
- IFC-based information exchange
- Engineering feasibility assessment

## Author

**Sepideh Barzegar**

GIS × BIM | Infrastructure | Spatial Analysis

[Professional Portfolio](https://septab.github.io/sepideh-gis-portfolio/)

## License

- **Application source code:** [MIT License](LICENSE)
- **Spatial datasets:** [Open Data Commons Open Database License (ODbL) v1.0](DATA_LICENSE.md)

The MIT License applies to the application source code and does not override the licensing conditions of the spatial datasets.

© OpenStreetMap contributors.
