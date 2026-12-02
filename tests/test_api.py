import pytest
from playwright.sync_api import sync_playwright, expect
import os
import time

TEST_URL = "http://localhost:5001"
RUN_ID = ""


def set_run_id():
    # Change run id after pipeline execution to enable the following tests
    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterGraphType":"_sim"}
        res = req_context.get("/runs", params=params, timeout=60000)
        
        global RUN_ID
        if len(res.json()["result"]) > 0:
            RUN_ID = os.path.basename(res.json()["result"][-1]).replace("config_sim","")
        else:
            RUN_ID = ""


def test_html():
    # Test:
    # - Request index.html

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        res = req_context.get("/")
        
        assert res.status == 200
        assert len(res.body()) > 0
        assert res.headers.get("content-type").split(";")[0] == "text/html"


def test_config_set_paths_missing_data():
    # Test:
    # - Try update paths in config
    # - Error if data is missing

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        # Missing value
        res = req_context.post("/configset", data={"key":"test"})
    
        assert res.status == 400
        assert res.json() == {"text":"failed: missing data"}

        # Missing key
        res = req_context.post("/configset", data={"value":"test"})
    
        assert res.status == 400
        assert res.json() == {"text":"failed: missing data"}


def test_config_set_paths():
    # Test:
    # - Update paths in config

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        paths = {"findspot_data":"tests\\testdata\\testdata_coins.csv",
                 "dataset-obverse":"testdata_cluster_obverse.json",
                 "dataset-reverse":"testdata_cluster_reverse.json",
                 "images_obverse":"tests\\testdata\\obverse",
                 "images_reverse":"tests\\testdata\\reverse",
                 "output_dir":"tests\\testdata",
                 "cache_dir":"cache"}
        for i in paths.keys():
            res = req_context.post("/configset", data={"key":i, "value":paths[i]})
        
            assert res.status == 200
            assert res.json() == {"text":"ok"}


def test_config_set_network_missing_data():
    # Test:
    # - Try update network settings in config
    # - Error if data is missing

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        # Missing value
        res = req_context.post("/configsetNetwork", data={"key":"test"})
    
        assert res.status == 400
        assert res.json() == {"text":"failed: missing data"}

        # Missing key
        res = req_context.post("/configsetNetwork", data={"value":"test"})
    
        assert res.status == 400
        assert res.json() == {"text":"failed: missing data"}


def test_config_set_network():
    # Test:
    # - Update network settings in config

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        network_settings = {"id_attribute":"id",
                            "node_attribute":"findspot",
                            "node_coordinates":"csv",
                            "lat_attribute":"lat",
                            "lon_attribute":"lon",
                            "edgetypes": [
                                {
                                    "attribute": ["dataset-obverse", "dataset-reverse"], 
                                    "display_groups": ["dataset-obverse", "dataset-reverse"], 
                                    "display_name": "Av + Rv", 
                                    "id": ""
                                },
                                {
                                    "attribute": ["dataset-obverse"], 
                                    "display_groups": ["dataset-obverse", "dataset-reverse"], 
                                    "display_name": "Av", 
                                    "id": "a"
                                }, 
                                {
                                    "attribute": ["dataset-reverse"], 
                                    "display_groups": ["dataset-obverse", "dataset-reverse"], 
                                    "display_name": "Rv", 
                                    "id": "r"
                                }
                            ],
                            "layers_attribute":"type",
                            "layers_type":"discrete",
                            "layers": [
                                {
                                    "layer_name": "A", 
                                    "layer_values": ["A"]
                                }, 
                                {
                                    "layer_name": "B", 
                                    "layer_values": ["B"]
                                }, 
                                {
                                    "layer_name": "C", 
                                    "layer_values": ["C"]
                                }, 
                                {
                                    "layer_name": "D", 
                                    "layer_values": ["D"]
                                }
                            ],
                            "filter":[],
                            "filter_range_difference":[],
                            "similarity_measure":"cosine",
                            "normalization":"true",
                            "edge_weight_threshold":"0.0",
                            "min_objects_per_node":"1",
                            "aggregated_layer_data":"false",
                            "inter_layer_coupling":"ordinal",
                            "n_perm":"100",
                            "network_export_format":[],
                            "sna_results_export_format":[],
                            "run_name":"test"
                            }
        for i in network_settings.keys():
            res = req_context.post("/configsetNetwork", data={"key":i, "value":network_settings[i]})
        
            assert res.status == 200
            assert res.json() == {"text":"ok"}


def test_config():
    # Test:
    # - Request current config

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        res = req_context.get("/config")
        
        assert res.status == 200
        assert len(res.json()) > 0
        assert "paths" in res.json().keys()


def test_analysis_data():
    # Test:
    # - Request analysis file list

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        expected = [["No cluster file", 0, 0, "", 0], ["testdata_cluster_obverse.json", 0, 0, "a", 0], ["testdata_cluster_reverse.json", 0, 0, "r", 0]]

        res = req_context.get("/analysislist")
        
        assert res.status == 200
        assert sorted(res.json()) == sorted(expected)


def test_sna_pipeline_all():
    # Test:
    # - Start SNA Pipeline

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        res = req_context.post("/snapipelineall", timeout=60000)

        assert res.status == 200
        assert res.json() == {"text": "All SNA Pipelines finished"}

    time.sleep(1)
    set_run_id()


def test_coin_img_ne():
    # Test:
    # - Request a coin image for a not existing run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"id":"testcoin1", "side":"a", "filterGraphType":"_sim", "filterRunId": ""}
        res = req_context.get("/coinimg", params=params)

        assert res.status == 200
        assert res.json() == {}


def test_coin_img():
    # Test:
    # - Request a coin image

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"id":"testcoin1", "side":"a", "filterGraphType":"_sim", "filterRunId": RUN_ID}
        res = req_context.get("/coinimg", params=params)
        
        assert res.status == 200
        assert res.headers.get("content-type") == "image/png"
        assert len(res.body()) > 0


def test_coinmatching_img_ne():
    # Test:
    # - Request coin matching image for a not existing run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"coinid1":"testcoin1", "coinid2":"testcoin2", "side":"r", "filterGraphType":"_sim", "filterRunId": ""}
        res = req_context.get("/coinmatching", params=params)
        
        assert res.status == 200
        assert res.json() == {}


def test_coinmatching_img():
    # Test:
    # - Request coin matching image

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"coinid1":"testcoin1", "coinid2":"testcoin2", "side":"r", "filterGraphType":"_sim", "filterRunId": RUN_ID}
        res = req_context.get("/coinmatching", params=params)
        
        assert res.status == 200
        assert res.headers.get("content-type") == "image/jpeg"
        assert len(res.body()) > 0


def test_graphdata_ne():
    # Test:
    # - Request graph data for a not existing run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/graphdata", params=params)
        
        assert res.status == 200
        assert res.json() == {"nodes":[], "edges":[]}


def test_graphdata():
    # Test:
    # - Request graph data

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/graphdata", params=params)
        
        assert res.status == 200
        assert len(res.json()) > 0
        assert len(res.json()["nodes"]) > 0
        assert len(res.json()["edges"]) > 0


def test_snametrics_node_ne():
    # Test:
    # - Request node metrics for a not exiisting run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/snametricsnode", params=params)

        assert res.status == 200
        assert res.json() == {}

        
def test_snametrics_node():
    # Test:
    # - Request node metrics

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/snametricsnode", params=params)

        assert res.status == 200
        assert len(res.json()) > 0


def test_snametrics_edge_ne():
    # Test:
    # - Request edge metrics for a not exiisting run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/snametricsedge", params=params)

        assert res.status == 200
        assert res.json() == {}

        
def test_snametrics_edge():
    # Test:
    # - Request edge metrics

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/snametricsedge", params=params)

        assert res.status == 200
        assert len(res.json()) > 0


def test_communities_ne():
    # Test:
    # - Request community data for a not exiisting run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/communities", params=params)

        assert res.status == 200
        assert res.json() == {"communities":[], "metadata":{}}

        
def test_communities():
    # Test:
    # - Request communitiy data

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/communities", params=params)

        assert res.status == 200
        assert len(res.json()) > 0


def test_snametrics_network_ne():
    # Test:
    # - Request network metrics for a not exiisting run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/snametricsnetwork", params=params)

        assert res.status == 200
        assert res.json() == {}

        
def test_snametrics_network():
    # Test:
    # - Request network metrics

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/snametricsnetwork", params=params)

        assert res.status == 200
        assert len(res.json()) > 0


def test_start_multilayer_analysis_ne():
    # Test:
    # - Start multilayer analysis for a not existing run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterAvRv":"", "filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/startmultilayeranalysis", params=params)

        assert res.status == 200
        assert res.json() == {}


def test_start_multilayer_analysis():
    # Test:
    # - Start multilayer analysis

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/startmultilayeranalysis", params=params, timeout=120000)

        assert res.status == 200
        assert res.json() == {"text":"Multilayer analysis finished"}


def test_multilayer_analysis_results_ne():
    # Test:
    # - Request multilayer analysis results for a not exiisting run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/multilayeranalysisresults", params=params)

        assert res.status == 200
        assert res.json() == {}

        
def test_multilayer_analysis_results():
    # Test:
    # - Request multilayer analysis results

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/multilayeranalysisresults", params=params)

        assert res.status == 200
        assert len(res.json()) > 0


def test_multilayer_network_ne():
    # Test:
    # - Request multilayer network for a not exiisting run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/multilayernetwork", params=params)

        assert res.status == 200
        assert res.json() == {}

        
def test_multilayer_network():
    # Test:
    # - Request multilayer network

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterTime":"X", "filterAvRv":"", "filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/multilayernetwork", params=params)
        
        assert res.status == 200
        assert len(res.json()) > 0
        assert len(res.json()["nodes"]) > 0
        assert len(res.json()["edges"]) > 0


def test_filter_options():
    # Test:
    # - Request filter options

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        res = req_context.get("/filteroptions", timeout=120000)

        assert res.status == 200
        assert len(res.json()) > 0


def test_runs_ne():
    # Test:
    # - Request runs for a not existing graph type ('_test')

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterGraphType":"_test"}
        res = req_context.get("/runs", params=params, timeout=60000)

        assert res.status == 200
        assert res.json() == {"result":[], "error":[]}


def test_runs():
    # Test:
    # - Request runs

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterGraphType":"_sim"}
        res = req_context.get("/runs", params=params)

        assert res.status == 200
        assert len(res.json()["result"]) > 0


def test_load_config_file_ne():
    # Test:
    # - Request config file for a not existing run

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterGraphType":"_sim", "filterRunId":""}
        res = req_context.get("/configfile", params=params)

        assert res.status == 200
        assert res.json() == {}


def test_load_config_file():
    # Test:
    # - Request config file

    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        params = {"filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.get("/configfile", params=params)

        assert res.status == 200
        assert len(res.json()) > 0
        assert len(res.json()["paths"]) > 0
        assert len(res.json()["network_settings"]) > 0


def test_delete_run_ne():
    # Test:
    # - Try to delete a not existing run
    
    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        data = {"filterGraphType":"_sim", "filterRunId":""}
        res = req_context.post("/deleteRun", data=data)

        assert res.status == 200
        assert res.json() == {"text":"ok"}


def test_delete_run():
    # Test:
    # - Try to delete a not existing run
    
    with sync_playwright() as p:
        req_context = p.request.new_context(base_url=TEST_URL)

        data = {"filterGraphType":"_sim", "filterRunId":RUN_ID}
        res = req_context.post("/deleteRun", data=data)

        time.sleep(1)
        assert res.status == 200
        assert res.json() == {"text":"ok"}

