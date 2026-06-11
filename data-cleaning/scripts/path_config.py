#!/usr/bin/env python3
"""
共享路径配置：
- 默认按当前 work4 工作区结构推导原始数据与输出目录
- 也支持通过环境变量覆盖
"""
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_CLEANING_DIR = os.path.dirname(SCRIPT_DIR)
PROJECT_ROOT = os.path.dirname(DATA_CLEANING_DIR)
WORKSPACE_ROOT = os.path.dirname(PROJECT_ROOT)

DEFAULT_DATASETS_DIR = os.path.join(
    WORKSPACE_ROOT, "2022vast.mc", "VAST-Challenge-2022", "Datasets"
)
DEFAULT_OUTPUT_DIR = os.path.join(DATA_CLEANING_DIR, "output")

DATASETS_DIR = os.environ.get("VAST_DATASETS_DIR", DEFAULT_DATASETS_DIR)
OUTPUT_DIR = os.environ.get("WORK4_OUTPUT_DIR", DEFAULT_OUTPUT_DIR)

ATTRIBUTES_DIR = os.path.join(DATASETS_DIR, "Attributes")
JOURNALS_DIR = os.path.join(DATASETS_DIR, "Journals")
ACTIVITY_LOGS_DIR = os.path.join(DATASETS_DIR, "Activity Logs")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def describe_paths():
    return {
        "datasets": DATASETS_DIR,
        "attributes": ATTRIBUTES_DIR,
        "journals": JOURNALS_DIR,
        "activity_logs": ACTIVITY_LOGS_DIR,
        "output": OUTPUT_DIR,
    }
