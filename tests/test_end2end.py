import pytest
from playwright.async_api import async_playwright, expect
import os

TEST_URL = "http://localhost:5001"

@pytest.mark.asyncio
async def test_load_page():
    # Test:
    # - Load page
    # - Check basic elements

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        
        response = await page.goto(TEST_URL)
        assert response.status == 200
        
        map = await page.query_selector("#map-container")
        fd_graph = await page.query_selector("#graph-container")
        data = await page.query_selector("#analysis-data-container")
        ml_net = await page.query_selector("#multilayer-network-container")
        layer_comp = await page.query_selector("#layer-comparison-container")
        tabbar = await page.query_selector("#tabbar-container")
        inspector = await page.query_selector("#inspector-container")
        settings = await page.query_selector("#settings-container")

        assert map is not None
        assert fd_graph is not None
        assert data is not None
        assert ml_net is not None
        assert layer_comp is not None
        assert tabbar is not None
        assert inspector is not None
        assert settings is not None

        await browser.close()


@pytest.mark.asyncio
async def test_analysis_data():
    # Test:
    # - Load analysis data page
    # - Buttons for settings and pipeline start visible

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        await page.goto(TEST_URL)
    
        expect.set_options(timeout=10000)

        btn = page.locator("#analysis-data-btn")
        await expect(btn).to_be_visible()
        await btn.click()
        file_list = page.locator("#analysis-list")
        assert file_list is not None    

        settings_button = page.locator("#sna-pipeline-settings")
        assert settings_button is not None
        await expect(settings_button).to_be_visible()

        start_button = page.locator("#start-sna")
        assert start_button is not None
        await expect(start_button).to_be_visible()

        await browser.close()


@pytest.mark.asyncio
async def test_load_settings():
    # Test:
    # - Open Settings
    # - Check settings pages and button

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        await page.goto(TEST_URL)

        expect.set_options(timeout=10000)

        btn = page.locator("#analysis-data-btn")
        await expect(btn).to_be_visible()
        await btn.click()
        
        settings_btn = page.locator("#sna-pipeline-settings")
        await expect(settings_btn).to_be_visible()
        await settings_btn.click()

        settings = page.locator("#settings")
        await expect(settings).to_be_visible()

        tabbar = page.locator("#settings-tabbar")
        await expect(tabbar).to_be_visible()

        save = page.locator("#save-sna-settings")
        await save.wait_for(state="visible")

        paths = page.locator("#paths-setting-section")
        await expect(paths).to_be_visible()

        data = page.locator("#data-setting-section")
        await expect(data).not_to_be_visible()
        
        filter = page.locator("#filter-setting-section")
        await expect(filter).not_to_be_visible()

        network = page.locator("#network-setting-section")
        await expect(network).not_to_be_visible()
        
        await browser.close()


@pytest.mark.asyncio
async def test_map_view():
    # Test:
    # - Load map and basic elements

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        await page.goto(TEST_URL)

        expect.set_options(timeout=10000)

        btn = page.locator("#map-graph-btn")
        await expect(btn).to_be_visible()
        await btn.click()

        # Map
        map_container = page.locator("#map-container")
        await expect(map_container).to_be_visible()
        tiles = page.locator("#map-container img[src*='tile']")
        await expect(tiles.first).to_be_visible()
        assert await tiles.count() > 0

        # Basic elements
        graphtype = page.locator("#graphtype")
        await expect(graphtype).to_be_visible()
        await graphtype.select_option("_sim")
        avrvfilter = page.locator("#avrvfilter")
        assert avrvfilter is not None
        time = page.locator("#timecontrol")
        assert time is not None
        filterbar = page.locator("#filter-bar")
        assert filterbar is not None
        runId = page.locator("#runId")
        assert runId is not None 
        edgeweight = page.locator("#edgeweight")
        await expect(edgeweight).to_be_visible()
        net_stats = page.locator("#network-stats")
        await expect(net_stats).to_be_visible()
        download = page.locator("#download-network")
        await expect(download).to_be_visible()

        await browser.close()


@pytest.mark.asyncio
async def test_fd_view():
    # Test:
    # - Load force graph view with basic elements

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        await page.goto(TEST_URL)

        expect.set_options(timeout=10000)

        btn = page.locator("#force-graph-btn")
        await expect(btn).to_be_visible()
        await btn.click()

        container = page.locator("#graph-container")
        await expect(container).to_be_visible()
        graphtype = page.locator("#graphtype")
        await expect(graphtype).to_be_visible()
        await graphtype.select_option("_sim")
        avrvfilter = page.locator("#avrvfilter")
        assert avrvfilter is not None
        time = page.locator("#timecontrol")
        assert time is not None
        filterbar = page.locator("#filter-bar")
        assert filterbar is not None
        runId = page.locator("#runId")
        assert runId is not None 
        edgeweight = page.locator("#edgeweight")
        await expect(edgeweight).to_be_visible()
        net_stats = page.locator("#network-stats")
        await expect(net_stats).to_be_visible()
        download = page.locator("#download-network")
        await expect(download).to_be_visible()

        await browser.close()


@pytest.mark.asyncio
async def test_mulitlayer_network():
    # Test:
    # - Load multilayer network view with basic elements

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        await page.goto(TEST_URL)
        
        expect.set_options(timeout=10000)

        page.on("dialog", lambda d: d.accept())
        btn = page.locator("#multilayer-network-btn")
        await expect(btn).to_be_visible()
        await btn.click()

        container = page.locator("#multilayer-network-container")
        await expect(container).to_be_visible()
        graphtype = page.locator("#graphtype")
        await expect(graphtype).to_be_visible()
        await graphtype.select_option("_sim")
        avrvfilter = page.locator("#avrvfilter")
        assert avrvfilter is not None
        filterbar = page.locator("#filter-bar")
        assert filterbar is not None
        runId = page.locator("#runId")
        assert runId is not None 
        edgeweight = page.locator("#edgeweight")
        await expect(edgeweight).to_be_visible()
        net_legend = page.locator("#network-legend")
        await expect(net_legend).to_be_visible()
        download = page.locator("#download-network")
        await expect(download).to_be_visible()

        await browser.close()


@pytest.mark.asyncio
async def test_mulitlayer_analysis():
    # Test:
    # - Load multilayer analysis view with basic elements

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        await page.goto(TEST_URL)

        expect.set_options(timeout=10000)

        page.on("dialog", lambda d: d.accept())
        btn = page.locator("#multilayer-analysis-btn")
        await expect(btn).to_be_visible()
        await btn.click()

        container = page.locator("#layer-comparison-container")
        await expect(container).to_be_visible()

        avrvfilter = page.locator("#avrvfilter-multilayer-container")
        assert avrvfilter is not None
        runId = page.locator("#runId-multilayer-container")
        assert runId is not None 
        start_btn = page.locator("#start-multilayer-analysis")
        await expect(start_btn).to_be_visible()

        result_container = page.locator("#multilayer-analysis-results")
        assert result_container is not None

        await browser.close()


@pytest.mark.asyncio
async def test_workflow_discrete_layer():
    # Test:
    # - Simulate a complete workflow
    # - Change input files & configurations
    # - Run network calculation
    # - Check network visualizations
    # - Run mutlilayer similarity analysis
    # - Check analysis results viusalizations
    # - Use discrete layers and nodes with coordinates

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        #browser = await p.chromium.launch()
        page = await browser.new_page()
        page.on("dialog", lambda dialog: dialog.accept())

        await page.goto(TEST_URL)
        
        expect.set_options(timeout=10000)

        # Step 1: Specify input files (with test data)
        await input_files(page)
            
        # Step 2: Specify network configurations
        await configurations(page)
            
        # Step 3: Run network calculation
        await run_network_calculation(page)

        # Step 4: Check map network visualization
        await check_map_view(page)
            
        # Step 5: Check forced directed network visualization
        await check_force_graph_view(page)

        # Step 6: Check multilayer network visualization
        await check_multilayer_network_view(page)

        # Step 7: Check multilayer similarity analysis view before similarity calculation
        await check_multilayer_analysis_before_calc(page)

        # Step 8: Run multilayer similarity analysis calculation
        await run_multilayer_similarity_calculation(page)

        # Step 9: Check multilayer similarity analysis view after similarity calculation
        await check_multilayer_analysis_after_calc(page)
    
        # Step 10: Delete the results from cache
        await delete_run(page)
            
        await page.wait_for_timeout(1000)
        await browser.close()


@pytest.mark.asyncio
async def test_workflow_continuous_layer():
    # Test:
    # - Simulate a complete workflow
    # - Change input files & configurations
    # - Run network calculation
    # - Check network visualizations
    # - Run mutlilayer similarity analysis
    # - Check analysis results viusalizations
    # - Use continuous layers and nodes without coordinates

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        #browser = await p.chromium.launch()
        page = await browser.new_page()
        page.on("dialog", lambda dialog: dialog.accept())

        await page.goto(TEST_URL)
        
        expect.set_options(timeout=10000)

        # Step 1: Specify input files (with test data)
        await input_files(page)
            
        # Step 2: Specify network configurations
        await configurations(page, "continuous", "")
            
        # Step 3: Run network calculation
        await run_network_calculation(page)

        # Step 4: Check map network visualization
        await check_map_view(page, "continuous", "")
            
        # Step 5: Check forced directed network visualization
        await check_force_graph_view(page, "")

        # Step 6: Check multilayer network visualization
        await check_multilayer_network_view(page, "continuous")

        # Step 7: Check multilayer similarity analysis view before similarity calculation
        await check_multilayer_analysis_before_calc(page)

        # Step 8: Run multilayer similarity analysis calculation
        await run_multilayer_similarity_calculation(page)

        # Step 9: Check multilayer similarity analysis view after similarity calculation
        await check_multilayer_analysis_after_calc(page)
    
        # Step 10: Delete the results from cache
        await delete_run(page)
            
        await page.wait_for_timeout(1000)
        await browser.close()


async def input_files(page):
    # Specify and load input files with test data

    # Open settings
    btn = page.locator("#analysis-data-btn")
    await expect(btn).to_be_visible()
    await btn.click()
    settings_btn = page.locator("#sna-pipeline-settings")
    await expect(settings_btn).to_be_visible()
    await settings_btn.click()
    tab_paths = page.locator("#tab-paths")
    await expect(tab_paths).to_be_visible()
    await tab_paths.click()

    # Change input files to test data files
    fs_data = page.locator("#findspot_data")
    await expect(fs_data).to_be_visible()
    await fs_data.fill("test")
    await page.locator("#settings-heading").click()
    
    warning = page.locator("#warning-paths")
    await expect(warning).to_be_visible()

    await fs_data.fill("tests\\testdata\\testdata_coins.csv")

    output = page.locator("#output_dir")
    await expect(output).to_be_visible()
    await output.fill("tests\\testdata")

    img_obv = page.locator("#images_obverse")
    await expect(img_obv).to_be_visible()
    await img_obv.fill("tests\\testdata\\obverse")

    img_rev = page.locator("#images_reverse")
    await expect(img_rev).to_be_visible()
    await img_rev.fill("tests\\testdata\\reverse")

    # Reload settings with new test data files
    reload = page.locator("#reload-sna-settings")
    await expect(reload).to_be_visible()
    await reload.click()
    warning = page.locator("#warning-paths")
    await expect(warning).not_to_be_visible()
    await expect(reload).not_to_be_visible()
    await page.locator("#save-sna-settings").wait_for(state="visible")

    # Select id attribute of test data
    tab_data = page.locator("#tab-data")
    await expect(tab_data).to_be_visible()
    await tab_data.click()
    tabbar = page.locator("#data-tabbar")
    await expect(tabbar).to_be_visible()
    tab_coins = page.locator("#tab-coins")
    await expect(tab_coins).to_be_visible()
    await tab_coins.click()
    id_select = page.locator("#id_attribute")
    await expect(id_select).to_be_visible()
    await id_select.select_option("id")

    # Save and close settings
    save_btn = page.locator("#save-sna-settings")
    await expect(save_btn).to_be_visible()
    await save_btn.click()    
    await page.locator("#save-check").wait_for(state="visible")
    close_settings_btn = page.locator("#close-settings")
    await expect(close_settings_btn).to_be_visible()
    await close_settings_btn.click()    

    # Change die study files
    await page.wait_for_timeout(500)
    await expect(page.locator("input[name='dataset-obverse'][value='testdata_cluster_obverse.json']")).to_be_visible()
    await page.locator("input[name='dataset-obverse'][value='testdata_cluster_obverse.json']").check()
    await expect(page.locator("input[name='dataset-reverse'][value='testdata_cluster_reverse.json']")).to_be_visible()
    await page.locator("input[name='dataset-reverse'][value='testdata_cluster_reverse.json']").check()
    await page.wait_for_timeout(500)


async def configurations(page, test_layers="discrete", test_coords="csv"):
    # Specify configurations to test the workflow

    # Open settings and wait for data attribtues to be loaded
    settings_btn = page.locator("#sna-pipeline-settings")
    await expect(settings_btn).to_be_visible()
    await settings_btn.click()
    save = page.locator("#save-sna-settings")
    await save.wait_for(state="visible")

    # Change data attribute configuration
    tab_data = page.locator("#tab-data")
    await expect(tab_data).to_be_visible()
    await tab_data.click()
    tabbar = page.locator("#data-tabbar")
    await expect(tabbar).to_be_visible()

    # Configurations for coins
    tab_coins = page.locator("#tab-coins")
    await expect(tab_coins).to_be_visible()
    await tab_coins.click()
    await expect(page.locator("#coin_description option")).to_have_count(9)
    coin_desc = page.locator("select#coin_description + .select2 .select2-selection--multiple")
    await expect(coin_desc).to_be_visible()
    await coin_desc.click()
    rf = page.locator("#range_filter")
    await expect(rf).to_be_visible()
    await expect(page.locator("#range_filter option")).to_have_count(2)
    await rf.select_option("no")

    # Configure nodes
    tab_node = page.locator("#tab-node")
    await expect(tab_node).to_be_visible()
    await tab_node.click()
    node = page.locator("#node_attribute")
    await expect(node).to_be_visible()
    await expect(page.locator("#node_attribute option")).to_have_count(9)
    await node.select_option("findspot")
    node_coord = page.locator("#node_coordinates")
    await expect(node_coord).to_be_visible()
    await expect(page.locator("#node_coordinates option")).to_have_count(3)
    await node_coord.select_option("")
    if test_coords == "csv":
        await node_coord.select_option("csv")
        lat_coord = page.locator("#lat_attribute")
        await expect(lat_coord).to_be_visible()
        await lat_coord.select_option("lat")
        lon_coord = page.locator("#lon_attribute")
        await expect(lon_coord).to_be_visible()
        await lon_coord.select_option("lon")

    # Configure edges
    tab_edges = page.locator("#tab-edges")
    await expect(tab_edges).to_be_visible()
    await tab_edges.click()
    add_edge = page.locator("#add-edgetype")
    await expect(add_edge).to_be_visible()
    # Add and delete edge
    await add_edge.click()
    del_edge = page.locator("#remove-0")
    await expect(del_edge).to_be_visible()
    await del_edge.click()
    edges = page.locator("#default-edgetypes")
    await expect(edges).to_be_visible()
    await edges.click()

    # Configure layers
    tab_layer = page.locator("#tab-layer")
    await expect(tab_layer).to_be_visible()
    await tab_layer.click()
    layer_attr = page.locator("#layers_attribute")
    await expect(layer_attr).to_be_visible()
    await expect(page.locator("#layers_attribute option")).to_have_count(9)
    await layer_attr.select_option("date")
    layer_type = page.locator("#layers_type")
    await expect(layer_type).to_be_visible()
    await expect(page.locator("#layers_type option")).to_have_count(2)
    await layer_type.select_option("continuous")
    add_layer = page.locator("#add-layer")
    await expect(add_layer).to_be_visible()
    # Add and delete layer
    await add_layer.click()
    del_layer = page.locator("#remove-layer-0")
    await expect(del_layer).to_be_visible()
    await del_layer.click()
    default_layers = page.locator("#default-layer")
    await expect(default_layers).to_be_visible()
    if test_layers == "discrete":
        await default_layers.click()
        # Click on default button changes layer attribute and type
        await expect(page.locator("#layers_attribute")).to_have_value("type")
        await expect(page.locator("#layers_type")).to_have_value("discrete")
    else:
        await expect(page.locator("#layer-range-info")).to_be_visible()
        
        # Define contiunous layers
        for i in range(4):
            await add_layer.click()
            layer_name = page.locator(f"#layer-{i}-layer_name")
            await expect(layer_name).to_be_visible()
            await layer_name.fill(f"{i*5+1} to {(i+1)*5}")
            layer_min = page.locator(f"#layer-{i}-layer_values-min")
            await expect(layer_min).to_be_visible()
            await layer_min.fill(f"{i*5+1}")
            layer_max = page.locator(f"#layer-{i}-layer_values-max")
            await expect(layer_max).to_be_visible()
            await layer_max.fill(f"{(i+1)*5}")
    


    # Open filter, check filter list elements and click behavior
    tab_filter = page.locator("#tab-filter")
    await expect(tab_filter).to_be_visible()
    await tab_filter.click()
    await expect(page.locator("#filter-list")).to_be_visible()
    await expect(page.locator("#filter-list .list-item")).to_have_count(9)

    # Check clicks on list items and checkboxes
    await page.locator("#filter-list .list-item div[id='3-toggle']").click()
    fs_filter = page.locator("#filter-list .list-item div[id='3-select-list']")
    await expect(fs_filter).to_be_visible()
    checkboxes = await page.locator("#filter-list .list-item div[id='3-select-list'] input[type='checkbox']").count()
    assert checkboxes == 14

    fs_checkbox_all = page.locator("#filter-list .list-item div[id='3-select-list'] input[id='filter-3-all']")
    await expect(fs_checkbox_all).to_be_visible()
    # Check 'Select all': assert that all checkboxes are selected
    await fs_checkbox_all.check()
    for i in range(13):
        await expect(page.locator(f"#filter-list .list-item div[id='3-select-list'] input[id='filter-3-{i}']")).to_be_checked()
    # Uncheck 'Select all': assert that the first checkbox is selected, all other checkboxes are not selected
    await fs_checkbox_all.uncheck()
    await expect(page.locator(f"#filter-list .list-item div[id='3-select-list'] input[id='filter-3-0']")).to_be_checked()
    for i in range(1,13):
        await expect(page.locator(f"#filter-list .list-item div[id='3-select-list'] input[id='filter-3-{i}']")).not_to_be_checked()
    await fs_checkbox_all.check()
    # Unceck one manually: 'Select all' is not selected
    await page.locator(f"#filter-list .list-item div[id='3-select-list'] input[id='filter-3-0']").uncheck()
    await expect(page.locator(f"#filter-list .list-item div[id='3-select-list'] input[id='filter-3-all']")).not_to_be_checked()
    # Check all manually: 'Select all' is selected
    await page.locator(f"#filter-list .list-item div[id='3-select-list'] input[id='filter-3-0']").check()
    await expect(page.locator(f"#filter-list .list-item div[id='3-select-list'] input[id='filter-3-all']")).to_be_checked()

    # Open network settings, check elements and change settings
    tab_network = page.locator("#tab-network")
    await expect(tab_network).to_be_visible()
    await tab_network.click()
    run_name = page.locator("#run_name")
    await expect(run_name).to_be_visible()
    await run_name.fill("test")
    sim_measure = page.locator("#similarity_measure")
    await expect(sim_measure).to_be_visible()
    norm = page.locator("#normalization")
    await expect(norm).to_be_visible()
    await expect(page.locator("#normalization option")).to_have_count(2)
    min_obj = page.locator("#min_objects_per_node")
    await expect(min_obj).to_be_visible()
    await min_obj.fill("1")
    min_weight = page.locator("#edge_weight_threshold")
    await expect(min_weight).to_be_visible()
    await min_weight.fill("0.0")
    agg = page.locator("#aggregated_layer_data")
    await expect(agg).to_be_visible()
    await expect(page.locator("#aggregated_layer_data option")).to_have_count(2)
    interlayer = page.locator("#inter_layer_coupling")
    await expect(interlayer).to_be_visible()
    await expect( page.locator("#inter_layer_coupling option")).to_have_count(3)
    await interlayer.select_option("ordinal")
    n_perm = page.locator("#n_perm")
    await expect(n_perm).to_be_visible()
    await n_perm.fill("100")
    net_exp_checkboxes = await page.locator("input[type='checkbox'][data-key='network_export_format']").all()
    for i in net_exp_checkboxes:
        await i.uncheck()
    sna_exp_checkboxes = await page.locator("input[type='checkbox'][data-key='sna_results_export_format']").all()
    for i in sna_exp_checkboxes:
        await i.uncheck()

    # Save and close settings
    await expect(save).to_be_visible()
    await save.click()
    await page.locator("#save-check").wait_for(state="visible")
    await page.locator("#close-settings").click()
    await expect(page.locator("#change-note")).to_be_visible()


async def run_network_calculation(page):
    # Start SNA Pipeline and wait until it is finished
    start_btn = page.locator("#start-sna")
    await expect(start_btn).to_be_visible()
    await start_btn.click()
    await page.locator("#sna-check").wait_for(state="visible")


async def check_map_view(page, test_layers="discrete", test_coords="csv"):
    # Check network visualization, filters and inspectors

    # Check map network view
    map_btn = page.locator("#map-graph-btn")
    await expect(map_btn).to_be_visible()
    await map_btn.click()
    await page.locator("#map-container").wait_for(state="visible")
    await page.wait_for_timeout(5000)

    # Select the latest run
    runId = page.locator("#runId")
    await expect(runId).to_be_visible()
    runId_opt = await page.locator("#runId option").count()
    await runId.select_option(index=runId_opt-1)
    last_val = await page.locator("#runId option:last-child").get_attribute("value")
    await expect(runId).to_have_value(last_val)
    await page.wait_for_timeout(5000)

    # Check run info inspector
    i_btn = page.locator("#runId-container button[id='info-selected-run']")
    await expect(i_btn).to_be_visible()
    await i_btn.click()
    await page.locator("#inspector").wait_for(state="visible")
    await page.wait_for_timeout(2000)
    await expect(page.locator("#sna-section")).to_be_visible()
    await expect(page.locator("#sna-section > *")).not_to_have_count(0)
    close_btn = page.locator("#close-inspector")
    await close_btn.wait_for(state="visible")
    await close_btn.click()

    # Check network statistics inspector
    stats_btn = page.locator("#network-stats")
    await expect(stats_btn).to_be_visible()
    await stats_btn.click()
    await page.locator("#inspector").wait_for(state="visible")
    await page.wait_for_timeout(2000)
    await expect(page.locator("#sna-section")).to_be_visible()
    await expect(page.locator("#sna-section > *")).not_to_have_count(0)
    close_btn = page.locator("#close-inspector")
    await close_btn.wait_for(state="visible")
    await close_btn.click()

    # Check filters and change values
    await expect(page.locator("#avrvfilter")).to_be_visible()
    await expect(page.locator("#avrvfilter option")).to_have_count(3)
    await page.locator("#avrvfilter").select_option("a")
    time = page.locator("#time-control")
    await  expect(time).to_be_visible()
    if test_layers == "discrete":
        await expect(page.locator("#times option")).to_have_count(5)
        await time.fill("1")
    else:
        await expect(page.locator("#time-control option")).to_have_count(5)
        await time.select_option("1")
    await expect(page.locator("#edgeweight")).to_be_visible()
    await expect(page.locator("#edges_thr option")).to_have_count(11)
    await page.locator("#edgeweight").fill("0.4")
    await page.wait_for_timeout(5000)

    if test_coords == "csv":

        # Check network visualization
        map_net = page.locator("#network-map svg")
        assert map_net is not None
        nodes = page.locator("#network-map .node")
        links = page.locator("#network-map .link")
        await expect(nodes).not_to_have_count(0)
        await expect(links).not_to_have_count(0)

        # Check node inspector
        node_manching = page.locator("#map-container g[id='Manching_A']")
        await node_manching.wait_for(state="visible")
        await expect(node_manching).to_be_visible()
        await node_manching.click()
        await page.locator("#inspector").wait_for(state="visible")
        await page.wait_for_timeout(5000)
        await expect(page.locator("#sna-section")).to_be_visible()
        await expect(page.locator("#sna-section > *")).not_to_have_count(0)
        close_btn = page.locator("#close-inspector")
        await close_btn.wait_for(state="visible")
        await close_btn.click()

        # Download network
        download_btn = page.locator("#download-network")
        await expect(download_btn).to_be_visible()
        async with page.expect_download() as d:
            await download_btn.click()
        download = await d.value
        assert "A_a" in download.suggested_filename
        assert download.suggested_filename.endswith(".png")
        download_path = await download.path()
        assert os.path.getsize(download_path) > 0

    else:
        await expect(page.locator("#visualization-info")).to_be_visible()


async def check_force_graph_view(page, test_coords="csv"):
    # Check network visualization and filters
    
    # Check force graph view
    fd_btn = page.locator("#force-graph-btn")
    await expect(fd_btn).to_be_visible()
    await fd_btn.click()
    await page.locator("#graph-container").wait_for(state="visible")
    await page.wait_for_timeout(5000)
    
    # Verify that the selected run and filters have not changed
    runId = page.locator("#runId")
    await expect(runId).to_be_visible()
    last_val = await page.locator("#runId option:last-child").get_attribute("value")
    await expect(runId).to_have_value(last_val)
    await expect(page.locator("#avrvfilter")).to_be_visible()
    await expect(page.locator("#avrvfilter")).to_have_value("a")
    await expect(page.locator("#time-control")).to_be_visible()
    await expect(page.locator("#time-control")).to_have_value("1")
    await expect(page.locator("#edgeweight")).to_be_visible()
    await expect(page.locator("#edgeweight")).to_have_value("0.4")

    if test_coords == "":
        await expect(page.locator("#visualization-info")).to_be_visible()

    # Check network visualization
    await expect(page.locator("#network")).to_be_visible()
    net = page.locator("#network svg")
    assert net is not None
    nodes = page.locator("#network .node")
    links = page.locator("#network .link")
    await expect(nodes).not_to_have_count(0)
    await expect(links).not_to_have_count(0)

    # Download network
    download_btn = page.locator("#download-network")
    await expect(download_btn).to_be_visible()
    async with page.expect_download() as d:
        await download_btn.click()
    download = await d.value
    assert any(i in download.suggested_filename for i in ["A_a","1-to-5_a"])
    assert download.suggested_filename.endswith(".png")
    download_path = await download.path()
    assert os.path.getsize(download_path) > 0


async def check_multilayer_network_view(page, test_layers="discrete"):
    # Check network visualizations, filters and inspector

    # Check multilayer network view
    mnet_btn = page.locator("#multilayer-network-btn")
    await expect(mnet_btn).to_be_visible()
    await mnet_btn.click()
    await page.locator("#multilayer-network-container").wait_for(state="visible")
    await page.wait_for_timeout(5000)

    # Check visualization
    multilayer_net = page.locator("canvas")
    await expect(multilayer_net).to_be_visible()

    # Verify that the selected run and filters have not changed and change
    runId = page.locator("#runId")
    await expect(runId).to_be_visible()
    last_val = await page.locator("#runId option:last-child").get_attribute("value")
    await expect(runId).to_have_value(last_val)
    await expect(page.locator("#avrvfilter")).to_be_visible()
    await expect(page.locator("#avrvfilter")).to_have_value("a")
    await page.locator("#avrvfilter").select_option("")
    time = page.locator("#time-control")
    await  expect(time).to_be_visible()
    await expect(time).to_have_value("1")
    if test_layers == "discrete":
        await time.fill("0")
    else:
        await time.select_option("0")
    await expect(page.locator("#edgeweight")).to_be_visible()
    await expect(page.locator("#edgeweight")).to_have_value("0.4")
    await page.locator("#edgeweight").fill("0")
    await page.wait_for_timeout(5000)
    
    # Check network legend inspector
    legend_btn = page.locator("#network-legend")
    await expect(legend_btn).to_be_visible()
    await legend_btn.click()
    await page.locator("#inspector").wait_for(state="visible")
    await page.wait_for_timeout(2000)
    await expect(page.locator("#sna-section")).to_be_visible()
    await expect(page.locator("#sna-section > *")).not_to_have_count(0)
    await expect(page.locator("#sna-section input[type='checkbox']")).to_have_count(4)
    if test_layers == "discrete":
        check_a = page.locator("#layer-A")
    else:
        check_a = page.locator("#layer-1-to-5")
    await expect(check_a).to_be_visible()
    await check_a.uncheck()
    layer_space = page.locator("#layer-space")
    await expect(layer_space).to_be_visible()
    await layer_space.fill("0")
    save_btn = page.locator("#save-multilayer-settings")
    await save_btn.wait_for(state="visible")
    await save_btn.click()
    close_btn = page.locator("#close-inspector")
    await close_btn.wait_for(state="visible")
    await close_btn.click()
    
    await page.wait_for_timeout(2000)
    await expect(multilayer_net).to_be_visible()

    # Download network
    download_btn = page.locator("#download-network")
    await expect(download_btn).to_be_visible()
    async with page.expect_download() as d:
        await download_btn.click()
    download = await d.value
    assert "Multilayer" in download.suggested_filename
    assert download.suggested_filename.endswith(".png")   
    download_path = await download.path()
    assert os.path.getsize(download_path) > 0


async def check_multilayer_analysis_before_calc(page):
    # Check view and results of global statistics and nodes metrics exists

    # Start and check multilayer analysis view
    mnet_analysis_btn = page.locator("#multilayer-analysis-btn")
    await expect(mnet_analysis_btn).to_be_visible()
    await mnet_analysis_btn.click()
    await page.locator("#layer-comparison-container").wait_for(state="visible")
    await page.wait_for_timeout(5000)

    # Select the latest run
    runId = page.locator("#runId-multilayer")
    await expect(runId).to_be_visible()
    runId_opt = await page.locator("#runId-multilayer option").count()
    await runId.select_option(index=runId_opt-1)
    last_val = await page.locator("#runId-multilayer option:last-child").get_attribute("value")
    await expect(runId).to_have_value(last_val)
    await page.wait_for_timeout(2000)

    # Check result list before calculation
    result_list = page.locator("#multilayer-analysis-results")
    await expect(result_list).to_be_visible()
    await expect(page.locator("#multilayer-analysis-results .list-item")).to_have_count(2)
    await expect(page.locator("#comparison-global-toggle")).to_be_visible()
    await expect(page.locator("#comparison-nodes-toggle")).to_be_visible()


async def run_multilayer_similarity_calculation(page):
    # Start similarity analysis calculation
    mnet_analysis_start_btn = page.locator("#start-multilayer-analysis")
    await expect(mnet_analysis_start_btn).to_be_visible()
    await mnet_analysis_start_btn.click()
    await page.locator("#multilayer-check").wait_for(state="visible")
    await expect(page.locator("#analysis-config")).to_be_visible()
    await page.wait_for_timeout(1000)


async def check_multilayer_analysis_after_calc(page):
    # Check visualization of the results of the multilayer similarity analysis
    
    # Verify that the selected run and filter have not changed
    runId = page.locator("#runId-multilayer")
    await expect(runId).to_be_visible()
    last_val = await page.locator("#runId-multilayer option:last-child").get_attribute("value")
    await expect(runId).to_have_value(last_val)
    await expect(page.locator("#avrvfilter-multilayer")).to_be_visible()
    await expect(page.locator("#avrvfilter-multilayer")).to_have_value("")

    # Check result list after calculation
    result_list = page.locator("#multilayer-analysis-results")
    await expect(result_list).to_be_visible()
    await expect(page.locator("#multilayer-analysis-results .list-item")).to_have_count(4)

    # Check global statistics overview
    global_tg = page.locator("#comparison-global-toggle")
    await expect(global_tg).to_be_visible()
    await global_tg.click()
    await expect(page.locator("#layer-comparison-global")).to_be_visible()
    await expect(page.locator("#layer-comparison-table")).to_be_visible()
    await expect(page.locator("#layer-comparison-table tbody tr")).not_to_have_count(0)
    await expect(page.locator("#layer-comparison-table tbody tr").first).to_be_visible()
    await global_tg.click()
    await expect(page.locator("#layer-comparison-global")).not_to_be_visible()

    # Check node metric development
    nodes_tg = page.locator("#comparison-nodes-toggle")
    await expect(nodes_tg).to_be_visible()
    await nodes_tg.click()
    await expect(page.locator("#node-development-charts")).to_be_visible()
    await expect(page.locator("#layer-comparison-nodes-1")).to_be_visible()
    await expect(page.locator("#layer-comparison-nodes-2")).to_be_visible()
    node_s1 = page.locator("#node-select-1")
    await expect(node_s1).to_be_visible()
    await expect(page.locator("#node-select-1 option")).to_have_count(13)
    await node_s1.select_option("Manching")
    metrics_s1 = page.locator("#metrics-select-1")
    await expect(metrics_s1).to_be_visible()
    await expect(page.locator("#metrics-select-1 option")).to_have_count(10)
    await metrics_s1.select_option("betweenness_centrality")
    await expect(page.locator("#node-activity-1 label")).to_contain_text("Node active in layers:")
    await expect(page.locator("#node-development-chart-1")).to_be_visible()
    await expect(page.locator("#chart-1")).to_be_visible()
    await expect(page.locator("#chart-1 circle")).to_have_count(4)
    # Download chart
    download_btn = page.locator("#download--1")
    await expect(download_btn).to_be_visible()
    async with page.expect_download() as d:
        await download_btn.click()
    download = await d.value
    assert "Manching_betweenness_centrality" in download.suggested_filename
    assert download.suggested_filename.endswith(".png")   
    await nodes_tg.click()
    await expect(page.locator("#node-development-charts")).not_to_be_visible()
    download_path = await download.path()
    assert os.path.getsize(download_path) > 0

    # Check statistics similarity
    stats_tg = page.locator("#comparison-stats-toggle")
    await expect(stats_tg).to_be_visible()
    await stats_tg.click()
    await expect(page.locator("#layer-comparison-stats")).to_be_visible()
    await expect(page.locator("#layer-comparison-stats svg")).to_have_count(4)
    charts = ["edge_overlap", "num_common_nodes", "clustering_coefficient", "avg_eigenvector_centrality"]
    for chart in charts:
        await expect(page.locator(f"#chart-{chart}")).to_be_visible()
        await expect(page.locator(f"#chart-{chart} rect")).to_have_count(16)
        await expect(page.locator(f"#chart-{chart} + div")).to_be_visible()
    # Download chart
    download_btn = page.locator("#download-edge_overlap")
    await expect(download_btn).to_be_visible()
    async with page.expect_download() as d:
        await download_btn.click()
    download = await d.value
    assert "edge_overlap" in download.suggested_filename
    assert download.suggested_filename.endswith(".png")   
    download_path = await download.path()
    assert os.path.getsize(download_path) > 0
    await stats_tg.click()
    await expect(page.locator("#layer-comparison-stats")).not_to_be_visible()

    # Check layer similarity
    layer_comp_tg = page.locator("#comparison-subnets-toggle")
    await expect(layer_comp_tg).to_be_visible()
    await layer_comp_tg.click()
    await expect(page.locator("#layer-comparison-subnets")).to_be_visible()
    await expect(page.locator("#layer-comparison-subnets svg")).to_have_count(4)
    charts = ["layer_similarity_weights", "layer_similarity_cosine", "layer_similarity_pearson_corr", "crosslayer_degree_correlation"]
    for chart in charts:
        await expect(page.locator(f"#chart-{chart}")).to_be_visible()
        await expect(page.locator(f"#chart-{chart} rect")).to_have_count(16)
        await expect(page.locator(f"#chart-{chart} + div")).to_be_visible()
    # Download chart
    download_btn = page.locator("#download-layer_similarity_weights")
    await expect(download_btn).to_be_visible()
    async with page.expect_download() as d:
        await download_btn.click()
    download = await d.value
    assert "layer_similarity_weights" in download.suggested_filename
    assert download.suggested_filename.endswith(".png")  
    download_path = await download.path()
    assert os.path.getsize(download_path) > 0
    await layer_comp_tg.click()
    await expect(page.locator("#layer-comparison-subnets")).not_to_be_visible()


async def delete_run(page):
    # Delete the selected run
    del_btn = page.locator("#runId-multilayer-container button[id='delete-selected-run']")
    await expect(del_btn).to_be_visible()
    await del_btn.click()
