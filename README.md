# Coin-Die-SNA

**Coin-Die-SNA** is a specialized web application designed for the network-analytical evaluation and visualization of numismatic die studies.

## Architecture & Submodule

This application relies on a modular backend to handle data processing and pipeline execution. This logic is encapsulated in the **Coin-Die-SNA-Interface** submodule.
The **Coin-Die-MultiSimNet** submodule extends the program to include multilayer similarity networks.

* **Backend / Interface:** [https://github.com/Lukas-Horst/Coin-Die-SNA-Interface](https://github.com/Lukas-Horst/Coin-Die-SNA-Interface)

* **Backend / MultiSimNet:** [https://github.com/alvbu/Coin-Die-MultiSimNet](https://github.com/alvbu/Coin-Die-MultiSimNet)

> **Cloning Note:** When cloning this repository, ensure you also initialize the submodules:
> ```bash
> git clone --recurse-submodules https://github.com/Frankfurt-BigDataLab/Coin-Die-SNA
> ```



## Installation & Dependencies

To run the application, you must install the necessary Python libraries. The requirements are split into four parts:

1.  **Main Application:** Install the dependencies for the web server and frontend logic found in the root directory.
    ```bash
    pip install -r requirements.txt
    ```

2.  **Interface Submodule:** Install the core dependencies for the backend interface.
    ```bash
    pip install -r Coin-Die-SNA-Interface/requirements.txt
    ```

3.  **Pipelines:** Depending on which analysis pipeline(s) you intend to use (e.g., *Auto-Die-Studies* or *DieStudyTool*), you must install their specific dependencies. These are located within the respective pipeline folders inside the submodule.
    ```bash
    # Example: Install requirements for Auto-Die-Studies
    pip install -r Coin-Die-SNA-Interface/die_studies/auto_die_studies/requirements.txt
    
    # Example: Install requirements for DieStudyTool
    pip install -r Coin-Die-SNA-Interface/die_studies/die_study_tool/requirements.txt
    ```

4. **MultiSimNet Submodule:** Install the dependencies for the backend submodule.
    ```bash
    pip install -r Coin-Die-MultiSimNet/requirements.txt
    ```

## Configuration

Premise: The server and the Browser are running on the same machine where the data is stored.

Before starting the server, you must setup the configuration in the `config.json` located in the interface directory. This file connects the web frontend with your local data and the analysis pipelines.

The parameters for the input files (section `paths`) and multilayer similarity network (section `network_settings`) can be configured via the web frontend. 

The following sections in the config are decisive for the application to function:

1.  **`paths`**:
    * Define the absolute paths to your image folders (`images_obverse`, `images_reverse`).
    * Link your metadata files (e.g., `findspot_data`, `die_ground_truth`).
    * Set the `output_dir` and `cache_dir`.

2.  **`visualization_settings`**:
    * Determine how the visual matching comparison in the inspector works (e.g., which algorithm ID to use).

3.  **`pipelines`**:
    * You must configure the specific pipeline referenced by your visualization settings (either `auto_die_studies` or `die_study_tool`).
    * Ensure the `install_path` to that pipeline is set correctly, as the frontend uses it to generate on-the-fly visualizations of keypoint matches.

4. **`network_settings`**:
    * Specify the general network configurations, data attributes and filters to model the multilayer similarity network


### Documentation
For a detailed guide on how to set up the configuration file, please refer to the documentation in the interface repository:
[**📖 Configuration Documentation**](https://github.com/Lukas-Horst/Coin-Die-SNA-Interface/blob/main/config/config_doc_en.md)

For details on the network configuration parameters, please refer to the documentation in the Coin-Die-MultiSimNet repository:
[**📖 Network Configuration Documentation**](https://github.com/alvbu/Coin-Die-MultiSimNet/blob/main/local_config_doc_en.md)

## Usage & Frontend

To view the results and start the application:

1.  Run the `webserver.py` script.
    ``` bash
    python webserver.py
    ```
2.  Open your browser at `http://localhost:5001`.

### Workflow
1. **Die Data Tab:** Select which die study result files (JSON) you want to use for the obverse and reverse analysis.
2. **Configurations:** Click the 'Network configuration & filter' button to configure the paths to the input data and network settings for the multilayer similarity network.
    * Please note: If the paths to the input files change, the settings must be reloaded.
3. **Start Analysis:** Click the 'Start SNA Pipeline' button to initialize the social network analysis pipeline. This may take a few seconds to process.
4. **Start Multilayer Analysis:** To start the layer similarity analysis for a calculated multilayer network, go to the 'Multilayer Analysis' tab, select the network and edge type using the 'Configurations' drop-down menus and start the analysis by clicking 'Start Multilayer Similarity Analysis'. This may take a few minutes to process.

### Visualization Features
* **Network selection:** Switch between network types with the drop down menu at the top bar. 
    * **For similarity networks:** Switch between network configurations, edge types or layers using the selections at the top bars and hide edges with low weights. Use the 'i' button to get information and the 'delete' button to delete the currently selection network configuration.
    * **Filters for bipartite netowrks:** Use the top bar to toggle between reverse/obverse datasets or filter coins by specific types (e.g., Allen Types).
* **Force Graph & Map View:** Navigate the networks by dragging and zooming. 
    * **Similarity networks:** These views visualize the similarities between the configured nodes (e.g. findspots) on one layer. Click on 'Network legend & statistics' to get information about the visualization and inspect this networks metrics.
    * **Bipartite networks:** These views visualize the relationships between dies and findspots.
* **Multilayer Network:** This view visualizes the mulitlayer network as a three-dimensional network. Navigate the network by zooming, rotating or moving it. Click on 'Network legend & settings' to get information about the visualization and adjust the visualization.
* **Multilayer Analysis:** This view visualizes the network and node metrics for all layers and the results of the multilayer similarity analysis.
* **Inspector:** Clicking a node reveals detailed SNA metrics and the list of associated coins.
* **Keypoint Visualization:** Select two coins within a cluster to view the calculated visual matches (edges/keypoints) generated by the configured pipeline.
* **Download:** Download all visualizations via 'Download image' or 'Download' buttons.


## Save & Resume work

The calculated networks and metrics are stored at a persistent `cache` directory on the server. 
If you shut down the server and restart later, the results from the last session will still be available. 

Additionally, the multilayer and similarity networks and analysis results can be saved in various export formats to a specified directory (refer to configuration).


## Known Issues

There are currently no known bugs.