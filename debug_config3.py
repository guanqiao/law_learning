# -*- coding: utf-8 -*-
import tempfile
import shutil
import os
from app.data.dynamic.config_manager import ConfigManager

print("=== Test: Check class variable DEFAULT_CONFIG ===")
print("Before any instance:")
print("DEFAULT_CONFIG sources:", ConfigManager.DEFAULT_CONFIG["sources"])
print("DEFAULT_CONFIG id:", id(ConfigManager.DEFAULT_CONFIG["sources"]))

print("\n=== Test 1: First instance ===")
temp_dir1 = tempfile.mkdtemp()
print("Temp dir 1:", temp_dir1)
try:
    manager1 = ConfigManager(temp_dir1)
    print("_config id:", id(manager1._config))
    print("_config sources id:", id(manager1._config["sources"]))
    print("DEFAULT_CONFIG sources id:", id(ConfigManager.DEFAULT_CONFIG["sources"]))
    
    config1 = manager1.get_config()
    print("Sources:", config1["sources"])
    print("Number of sources:", len(config1["sources"]))
    
    print("\n=== Test 2: Add source ===")
    source_config = {
        "name": "custom_json",
        "type": "json",
        "enabled": True,
        "priority": 5,
        "file_path": "custom_questions.json"
    }
    manager1.add_source(source_config)
    
    print("After add:")
    print("_config sources:", manager1._config["sources"])
    print("_config sources id:", id(manager1._config["sources"]))
    print("DEFAULT_CONFIG sources:", ConfigManager.DEFAULT_CONFIG["sources"])
    print("DEFAULT_CONFIG sources id:", id(ConfigManager.DEFAULT_CONFIG["sources"]))
    
finally:
    shutil.rmtree(temp_dir1)

print("\n=== Test 3: Check DEFAULT_CONFIG after first instance ===")
print("DEFAULT_CONFIG sources:", ConfigManager.DEFAULT_CONFIG["sources"])
print("DEFAULT_CONFIG source count:", len(ConfigManager.DEFAULT_CONFIG["sources"]))

print("\n=== Test 4: Second fresh instance ===")
temp_dir2 = tempfile.mkdtemp()
print("Temp dir 2:", temp_dir2)
try:
    manager2 = ConfigManager(temp_dir2)
    print("_config id:", id(manager2._config))
    print("_config sources id:", id(manager2._config["sources"]))
    print("DEFAULT_CONFIG sources id:", id(ConfigManager.DEFAULT_CONFIG["sources"]))
    
    config2 = manager2.get_config()
    print("Sources:", config2["sources"])
    print("Number of sources:", len(config2["sources"]))
finally:
    shutil.rmtree(temp_dir2)
